import logging
from copy import deepcopy
from datetime import datetime
from typing import List

from app.sim_engine.core.planner.entities import InputPlanningData
from app.sim_engine.core.planner.planning_matrix import get_planning_data
from app.sim_engine.core.props import PlannedTrip
from app.sim_engine.core.simulations.truck import Truck
from app.sim_engine.core.simulations.utils.dependency_resolver import DependencyResolver as DR
from app.sim_engine.enums import ObjectType
from app.sim_engine.states import TruckState

logger = logging.getLogger(__name__)


class GreedySolver:

    def __init__(self, planning_data: InputPlanningData = None):
        env = DR.env()

        self.sim_context = env.sim_context
        self._raw_sim_data = env.sim_data
        self._sim_data = deepcopy(env.sim_data)
        self._planning_data = planning_data

        self.exclude_objects: dict[ObjectType, list] = {
            ObjectType.TRUCK: [],
            ObjectType.SHOVEL: [],
            ObjectType.UNLOAD: []
        }

    def _refresh_data(self):
        self._sim_data = deepcopy(self._raw_sim_data)
        self._planning_data = None

    @property
    def sim_data(self):
        return self._sim_data

    @property
    def planning_data(self) -> InputPlanningData:
        if not self._planning_data:
            self._planning_data = get_planning_data(self.sim_data)
        return self._planning_data

    def _included_object(self, object_type: ObjectType, object_id: int):
        self.exclude_objects[object_type].remove(object_id)

    def _excluded_object(self, object_type: ObjectType, object_id: int):
        self.exclude_objects[object_type].append(object_id)

    def _included_objects(self, objects: list[tuple[int, ObjectType]]):
        for obj in objects:
            self._included_object(object_type=obj[1], object_id=obj[0])

    def _excluded_objects(self, objects: list[tuple[int, ObjectType]]):
        for obj in objects:
            self._excluded_object(object_type=obj[1], object_id=obj[0])

    def _update_trucks_position(self, truck_id, sim_truck):
        truck = self.sim_data.trucks[truck_id]
        truck.initial_lat = sim_truck.position.lat
        truck.initial_lon = sim_truck.position.lon
        truck.initial_edge_id = sim_truck.edge.index if sim_truck.edge else None

    def _update_sim_data(self):
        for truck_id in self.exclude_objects[ObjectType.TRUCK]:
            self.sim_data.trucks.pop(truck_id, None)

        for shovel_id in self.exclude_objects[ObjectType.SHOVEL]:
            self.sim_data.shovels.pop(shovel_id, None)

        for unload_id in self.exclude_objects[ObjectType.UNLOAD]:
            self.sim_data.unloads.pop(unload_id, None)

    @staticmethod
    def _reset_cycle(sim_truck):
        if sim_truck.state in [
            TruckState.MOVING_EMPTY,
            TruckState.WAITING,
        ]:
            sim_truck.process.interrupt()

    def rebuild_planning_data(
            self,
            start_time=None,
            end_time=None,
            excluded_object: tuple[int, ObjectType] = None,
            included_object: tuple[int, ObjectType] = None
    ):
        self._refresh_data()

        if start_time:
            self.sim_data.start_time = start_time
        if end_time:
            self.sim_data.end_time = end_time

        if excluded_object:
            self._excluded_object(object_type=excluded_object[1], object_id=excluded_object[0])

        elif included_object:
            self._included_object(object_type=included_object[1], object_id=included_object[0])

        self._update_sim_data()

        for truck_id in self.sim_data.trucks.keys():
            truck = self.sim_context.trucks.get(truck_id)
            logger.debug(f"rebuild truck: {truck.name} id: {truck.id}")
            self._update_trucks_position(truck_id, truck)
            self._reset_cycle(truck)

    def rebuild_planning_data_cascade(
            self,
            start_time: datetime | None = None,
            end_time: datetime | None = None,
            excluded_objects: List[tuple[int, ObjectType]] | None = None,
            included_objects: List[tuple[int, ObjectType]] | None = None
    ):
        self._refresh_data()

        if start_time:
            self.sim_data.start_time = start_time
        if end_time:
            self.sim_data.end_time = end_time

        if excluded_objects:
            self._excluded_objects(excluded_objects)
        elif included_objects:
            self._included_objects(included_objects)

        self._update_sim_data()

        for truck_id in self.sim_data.trucks.keys():
            truck = self.sim_context.trucks.get(truck_id)
            logger.debug(f"rebuild truck: {truck.name}")
            self._update_trucks_position(truck_id, truck)
            self._reset_cycle(truck)

    def find_trucks_to_shovel(self, shovel):
        trucks = []
        for truck in self.sim_context.trucks.values():
            if truck.shovel and truck.shovel.id == shovel.id and truck.state == TruckState.MOVING_EMPTY:
                trucks.append(truck)
        return trucks

    def find_trucks_to_unload(self, unload):
        trucks = []
        for truck in self.sim_context.trucks.values():
            if truck.unload and truck.unload.id == unload.id:
                trucks.append(truck)
        return trucks

    def _get_moving_trucks_to_shovel(self, shovel, truck):
        """
            Получает самосвалы, движущиеся к экскаватору.
            Отбирает только те самосвалы, которые приедут к экскаватору раньше нашего самосвала.
            Результат отсортирован по времени прибытия.
        """
        moving_trucks = self.find_trucks_to_shovel(shovel)

        filtered_trucks = list(filter(
            lambda moving_truck: self.planning_data.T_start[(moving_truck.id, shovel.id)] <=
                                 self.planning_data.T_start[(truck.id, shovel.id)],
            moving_trucks
        ))

        return filtered_trucks

    def _calculate_wait_time_at_shovel(self, shovel, truck):
        """Рассчитывает время ожидания у экскаватора"""
        moving_trucks = self._get_moving_trucks_to_shovel(shovel, truck)
        trucks_count = len(shovel.trucks_queue) + len(moving_trucks)
        return trucks_count * self.planning_data.T_load[(truck.id, shovel.id)]

    def _calculate_wait_time_at_unload(self, unload, truck):
        """Рассчитывает время ожидания у площадки разгрузки"""
        moving_trucks = self.find_trucks_to_unload(unload)
        truck_groups_count = (len(unload.trucks_queue) + len(moving_trucks)) // unload.properties.trucks_at_once
        return truck_groups_count * self.planning_data.T_unload[(truck.id, unload.id)]

    def _calculate_cycle_time(self, truck, shovel, unload):
        """Рассчитывает полное время цикла для связки (экскаватор, площадка разгрузки)"""
        wait_shovel = self._calculate_wait_time_at_shovel(shovel, truck)
        wait_unload = self._calculate_wait_time_at_unload(unload, truck)

        cycle_time = (
                self.planning_data.T_start[(truck.id, shovel.id)] +
                wait_shovel +
                self.planning_data.T_load[(truck.id, shovel.id)] +
                self.planning_data.T_haul[(truck.id, shovel.id, unload.id)] +
                wait_unload +
                self.planning_data.T_unload[(truck.id, unload.id)] +
                self.planning_data.T_return[(truck.id, unload.id, shovel.id)]
        )
        return cycle_time

    def _calculate_score(self, truck, shovel, cycle_time):
        """Рассчитывает оценку эффективности для связки (экскаватор, площадка разгрузки)"""
        tons = self.planning_data.m_tons[(truck.id, shovel.id)]
        return tons / cycle_time

    def _evaluate_trip_option(self, truck, shovel, unload):
        """Оценивает один вариант рейса (экскаватор -> площадка разгрузки)"""
        cycle_time = self._calculate_cycle_time(truck, shovel, unload)
        score = self._calculate_score(truck, shovel, cycle_time)

        return shovel, unload, cycle_time, score

    def choose_next_trip(self, truck, now: int):
        """Выбирает лучшую связку (shovel, unload) для данного самосвала"""
        best_score, best_choice = -1, None
        choices = []

        for shovel_id in self.sim_data.shovels.keys():
            shovel = self.sim_context.shovels[shovel_id]

            for unload_id in self.sim_data.unloads.keys():
                unload = self.sim_context.unloads[unload_id]

                trip_evaluation = self._evaluate_trip_option(truck, shovel, unload)
                if trip_evaluation is None:
                    continue

                shovel_obj, unload_obj, cycle_time, score = trip_evaluation
                choices.append((shovel_obj.name, unload_obj.name, cycle_time, score))

                if score > best_score:
                    best_score = score
                    best_choice = trip_evaluation

        logger.debug(f"Choose trip for Track:{truck.name}; time: {truck.current_time}")
        logger.debug(f"Choices:{choices}")
        return best_choice

    def assign_trip(self, truck: Truck, now: int) -> PlannedTrip | None:
        """Формирует новый PlannedTrip и обновляет маршруты для самосвала"""

        try:
            choice = self.choose_next_trip(truck, now)
        except KeyError:
            logger.warning(f"Choose new trip impossible! Key error in planning data.")
            choice = None

        if not choice:
            return None

        shovel, unld, cycle_time, score = choice

        trip = PlannedTrip(
            truck_id=truck.id,
            shovel_id=shovel.id,
            unload_id=unld.id,
            order=1
        )
        return trip
