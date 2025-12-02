from datetime import datetime

import pytest
from unittest.mock import Mock, patch

from app.sim_engine.core.calculations.trucks_needed import TrucksNeededCalculator
from app.sim_engine.core.simulations.utils.statistic_service import StatisticService


# region StatisticService tests
class TestStatisticService:

    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.service = StatisticService()

    # Тесты для calculate_trucks_needed
    @patch('app.sim_engine.core.simulations.utils.dependency_resolver.DependencyResolver.env')
    @patch('app.sim_engine.core.simulations.utils.helpers.sim_duration')
    @patch('app.sim_engine.core.calculations.trucks_needed.TrucksNeededCalculator.calculate_trucks_needed')
    def test_calculate_trucks_needed_success(self, mock_calculator, mock_sim_duration, mock_env):
        """Успешный расчет количества самосвалов"""
        # Мокируем зависимости
        mock_sim_data = Mock()
        mock_sim_data.shovels = {1: Mock(), 2: Mock()}
        mock_sim_data.unloads = {1: Mock()}
        mock_sim_data.lunch_times = []
        mock_env.return_value.sim_data = mock_sim_data
        mock_sim_duration.return_value = 3600
        mock_calculator.return_value = 8.5

        # Заполняем статистику тестовыми данными
        self.service.shovel_stats.load_durations = [10, 15, 12, 18]
        self.service.unload_stats.unload_durations = [5, 7, 6]
        self.service.truck_stats.moving_loaded_duration = [20, 25, 22]
        self.service.truck_stats.moving_empty_duration = [18, 23, 20]
        self.service.shovel_stats.truck_arrival_waiting_durations = [2, 3, 1]
        self.service.unload_stats.truck_arrival_waiting_durations = [1, 2]
        self.service.shovel_stats.totals.repairs_duration = 100
        self.service.shovel_stats.totals.planned_idles_duration = 200
        self.service.shovel_stats.totals.blast_waiting_duration = 150
        self.service.shovel_stats.totals.lunches_duration = 300

        result = self.service.calculate_trucks_needed(0.85)

        assert result == 8.5
        mock_calculator.assert_called_once()

    @patch('app.sim_engine.core.simulations.utils.dependency_resolver.DependencyResolver.env')
    @patch('app.sim_engine.core.simulations.utils.helpers.sim_duration')
    @patch('app.sim_engine.core.calculations.trucks_needed.TrucksNeededCalculator.calculate_trucks_needed')
    def test_calculate_trucks_needed_infinity_result(self, mock_calculator, mock_sim_duration, mock_env):
        """Тест когда калькулятор возвращает бесконечность"""
        mock_sim_data = Mock()
        mock_sim_data.shovels = {1: Mock()}
        mock_sim_data.unloads = {1: Mock()}
        mock_sim_data.lunch_times = []
        mock_env.return_value.sim_data = mock_sim_data
        mock_sim_duration.return_value = 3600
        mock_calculator.return_value = float('inf')

        result = self.service.calculate_trucks_needed()
        assert result is None

    def test_calculate_trucks_needed_exception_handling(self):
        """Тест обработки исключений в calculate_trucks_needed"""
        service = StatisticService()

        with patch('app.sim_engine.core.simulations.utils.dependency_resolver.DependencyResolver.env') as mock_dr_env, \
                patch('app.sim_engine.core.simulations.utils.helpers.sim_duration') as mock_sim_duration:
            mock_env = Mock()
            mock_sim_data = Mock()
            mock_sim_data.shovels = {1: Mock()}
            mock_sim_data.unloads = {1: Mock()}
            mock_sim_data.lunch_times = []
            mock_env.sim_data = mock_sim_data
            mock_dr_env.return_value = mock_env
            mock_sim_duration.side_effect = Exception("Simulation error")

            # Должен вернуть None при исключении
            result = service.calculate_trucks_needed(0.8)
            assert result is None

    # Тесты для calculate_performance_improvement
    def test_calculate_performance_improvement_no_improvement_needed(self):
        """Тест когда дополнительных самосвалов не требуется"""
        result = self.service.calculate_performance_improvement(
            trucks_needed=5,
            trucks_quantity=10,
            trips_quantity=100,
            weight_total=5000.0
        )
        assert result is None

    def test_calculate_performance_improvement_with_improvement(self):
        """Тест когда требуются дополнительные самосвалы"""
        result = self.service.calculate_performance_improvement(
            trucks_needed=10,
            trucks_quantity=5,
            trips_quantity=100,
            weight_total=5000.0
        )
        expected = 5 * (5000.0 / 100)  # 5 дополнительных самосвалов * 50 тонн за рейс
        assert result == expected

    def test_calculate_performance_improvement_zero_trips(self):
        """Тест с нулевым количеством рейсов"""
        result = self.service.calculate_performance_improvement(
            trucks_needed=10,
            trucks_quantity=5,
            trips_quantity=0,
            weight_total=0.0
        )
        assert result is None

    def test_calculate_performance_improvement_equal_trucks(self):
        """Тест когда количество самосвалов равно требуемому"""
        result = self.service.calculate_performance_improvement(
            trucks_needed=10,
            trucks_quantity=10,
            trips_quantity=100,
            weight_total=5000.0
        )
        assert result is None

    # Тесты для calculate_summary
    @patch.object(StatisticService, 'calculate_trucks_needed')
    def test_calculate_summary_success_with_improvement(self, mock_calculate_trucks):
        """Успешное формирование сводки с улучшением производительности"""
        mock_calculate_trucks.return_value = 15.7

        result = self.service.calculate_summary(
            target_shovels_utilization=0.9,
            trucks_quantity=10,
            trips_quantity=200,
            weight_total=10000.0
        )

        expected_improvement = 5 * (10000.0 / 200)  # 5.7 самосвалов * 50 тонн за рейс
        assert result['trucks_needed'] == 15  # округлено до int
        assert result['performance_improvement'] == expected_improvement
        mock_calculate_trucks.assert_called_once_with(0.9)

    @patch.object(StatisticService, 'calculate_trucks_needed')
    def test_calculate_summary_no_improvement_needed(self, mock_calculate_trucks):
        """Сводка когда улучшение не требуется"""
        mock_calculate_trucks.return_value = 8

        result = self.service.calculate_summary(
            target_shovels_utilization=0.85,
            trucks_quantity=10,
            trips_quantity=150,
            weight_total=7500.0
        )

        assert result['trucks_needed'] == 8
        assert result['performance_improvement'] is None

    @patch.object(StatisticService, 'calculate_trucks_needed')
    def test_calculate_summary_calculator_returns_none(self, mock_calculate_trucks):
        """Сводка когда калькулятор не смог посчитать"""
        mock_calculate_trucks.return_value = None

        result = self.service.calculate_summary(
            target_shovels_utilization=0.9,
            trucks_quantity=10,
            trips_quantity=100,
            weight_total=5000.0
        )

        assert result['trucks_needed'] is None
        assert result['performance_improvement'] is None

    def test_full_statistics_workflow_with_prepared_data(self):
        """
        Тест полного workflow с готовыми данными, якобы собранными за время симуляции
        """
        # Создаем сервис статистики
        statistic_service = StatisticService()

        # Заранее заполняем статистику готовыми данными, как будто они собраны за симуляцию
        # Данные для экскаваторов
        statistic_service.shovel_stats.load_durations = [295.5, 312.8, 288.3, 301.2, 297.6, 309.4, 292.1, 305.7]
        statistic_service.shovel_stats.truck_arrival_waiting_durations = [45.2, 67.8, 23.4, 89.1, 34.6, 56.7, 12.3]

        # Суммарные показатели экскаваторов
        statistic_service.shovel_stats.totals.repairs_duration = 1845.2  # 30.75 минут
        statistic_service.shovel_stats.totals.planned_idles_duration = 1230.8  # 20.5 минут
        statistic_service.shovel_stats.totals.blast_waiting_duration = 921.6  # 15.36 минут
        statistic_service.shovel_stats.totals.lunches_duration = 10800.0  # 3 часа (уже учтены обеды)

        # Данные для пунктов разгрузки
        statistic_service.unload_stats.unload_durations = [178.3, 165.7, 189.2, 172.8, 181.5, 169.4]
        statistic_service.unload_stats.truck_arrival_waiting_durations = [28.4, 42.1, 15.7, 38.9, 22.6]

        # Данные для самосвалов
        statistic_service.truck_stats.moving_loaded_duration = [885.4, 912.7, 867.3, 898.6, 924.1, 876.9]
        statistic_service.truck_stats.moving_empty_duration = [723.8, 745.2, 708.9, 736.4, 752.7, 715.3]

        # Мокируем внешние зависимости
        with patch('app.sim_engine.core.simulations.utils.dependency_resolver.DependencyResolver.env') as mock_dr_env, \
                patch('app.sim_engine.core.simulations.utils.helpers.sim_duration') as mock_sim_duration, \
                patch('app.sim_engine.core.calculations.trucks_needed.TrucksNeededCalculator.calculate_trucks_needed') as mock_calculator:
            # Создаем мок для env() который возвращает sim_data
            mock_env = Mock()
            mock_sim_data = Mock()
            mock_sim_data.shovels = {1: Mock(), 2: Mock(), 3: Mock()}  # 3 экскаватора
            mock_sim_data.unloads = {1: Mock(), 2: Mock()}  # 2 пункта разгрузки
            mock_sim_data.lunch_times = [
                (
                    datetime(year=2025, month=1, day=1, hour=0),
                    datetime(year=2025, month=1, day=1, hour=1)
                 ),
            ]
            mock_env.sim_data = mock_sim_data
            mock_env.sim_data.duration = 32400.0 # 9 часов симуляции в секундах

            mock_dr_env.return_value = mock_env

            # Настраиваем мок калькулятора для возврата реалистичного значения
            mock_calculator.return_value = 14.3  # калькулятор предлагает 14.3 самосвалов

            # Шаг 1: Вызываем расчет требуемого количества самосвалов
            trucks_needed = statistic_service.calculate_trucks_needed(target_shovels_utilization=0.85)

            # Проверяем что калькулятор был вызван с правильными параметрами
            mock_calculator.assert_called_once()
            call_args = mock_calculator.call_args[1]

            # Валидация параметров, переданных в калькулятор
            assert call_args['target_shovels_utilization'] == 0.85
            assert call_args['duration'] == 32400.0
            assert call_args['shovels_quantity'] == 3
            assert call_args['unloads_quantity'] == 2

            # Проверяем статистические параметры
            assert call_args['mean_load_duration'] == pytest.approx(301.3, rel=0.1)  # среднее из наших данных
            assert call_args['mean_unload_duration'] == pytest.approx(176.2, rel=0.1)
            assert call_args['mean_moving_loaded_duration'] == pytest.approx(894.2, rel=0.1)
            assert call_args['mean_moving_empty_duration'] == pytest.approx(730.4, rel=0.1)

            # Проверяем что lunches_duration был пересчитан корректно
            expected_lunches_duration = 3600 * 3  # 1 час обеда * 3 экскаватора
            assert statistic_service.shovel_stats.totals.lunches_duration == expected_lunches_duration

            # Проверяем результат расчета
            assert trucks_needed == 14.3

            # Шаг 2: Вызываем расчет сводки с дополнительными параметрами производительности
            summary = statistic_service.calculate_summary(
                target_shovels_utilization=0.85,
                trucks_quantity=12,  # текущее количество самосвалов
                trips_quantity=187,  # выполнено рейсов за симуляцию
                weight_total=93500.0  # перевезено тонн
            )

            # Проверяем структуру и корректность сводки
            assert summary is not None
            assert summary['trucks_needed'] == 14  # округленное значение (14.3 -> 14)

            # Проверяем расчет улучшения производительности
            # trucks_needed = 14, trucks_quantity = 12, trucks_to_add = 2
            # average_trip_weight = 93500 / 187 = 500.0
            # expected_improvement = 2 * 500.0 = 1000.0
            expected_improvement = 2 * (93500.0 / 187)
            assert summary['performance_improvement'] == pytest.approx(expected_improvement)

            # Дополнительные проверки целостности данных
            assert len(statistic_service.shovel_stats.load_durations) == 8
            assert len(statistic_service.unload_stats.unload_durations) == 6
            assert len(statistic_service.truck_stats.moving_loaded_duration) == 6
            assert statistic_service.shovel_stats.totals.repairs_duration == 1845.2


# Дополнительные тесты для вспомогательных методов
class TestStatisticServiceHelpers:

    def test_calculate_mean(self):
        service = StatisticService()

        # Нормальный случай
        assert service._calculate_mean([1, 2, 3, 4, 5]) == 3.0
        assert service._calculate_mean([10.5, 20.5, 30.5]) == 20.5

        # Пустой список
        assert service._calculate_mean([]) is None

    def test_calculate_variance(self):
        service = StatisticService()

        # Нормальный случай
        data = [1, 2, 3, 4, 5]
        mean = service._calculate_mean(data)
        expected_variance = sum((x - mean) ** 2 for x in data) / (len(data) - 1)
        assert service._calculate_variance(data) == pytest.approx(expected_variance)

        # Меньше 2 элементов
        assert service._calculate_variance([1]) is None
        assert service._calculate_variance([]) is None

# endregion


# region TrucksNeededCalculator tests
class TestTrucksNeededCalculator:

    # Тесты для _erlang_c
    def test_erlang_c_normal_case(self):
        """Тест нормального случая расчета Erlang C"""
        result = TrucksNeededCalculator._erlang_c(lam=2, mu=1, c=3)
        assert 0 <= result <= 1

    def test_erlang_c_rho_equal_1(self):
        """Тест когда коэффициент загрузки равен 1"""
        result = TrucksNeededCalculator._erlang_c(lam=3, mu=1, c=3)
        assert result == 1.0

    def test_erlang_c_rho_greater_than_1(self):
        """Тест когда коэффициент загрузки больше 1"""
        result = TrucksNeededCalculator._erlang_c(lam=4, mu=1, c=3)
        assert result == 1.0

    # Тесты для _Wq_allen_cunneen
    def test_wq_allen_cunneen_normal_case(self):
        """Тест нормального случая Allen-Cunneen"""
        with patch.object(TrucksNeededCalculator, '_erlang_c', return_value=0.3):
            result = TrucksNeededCalculator._Wq_allen_cunneen(
                lam=2, mu=1, c=3, ca2=1.0, cs2=1.0
            )
            expected = 0.5 * (1.0 + 1.0) * (0.3 / (3 * 1 - 2))
            assert result == pytest.approx(expected)

    def test_wq_allen_cunneen_rho_equal_1(self):
        """Тест когда коэффициент загрузки равен 1"""
        result = TrucksNeededCalculator._Wq_allen_cunneen(
            lam=3, mu=1, c=3, ca2=1.0, cs2=1.0
        )
        assert result == float('inf')

    # Тесты для _trucks_needed
    def test_trucks_needed_basic_calculation(self):
        """Базовый расчет требуемого количества самосвалов (в секундах)"""
        result = TrucksNeededCalculator._trucks_needed(
            u_star=0.9,
            M=3,  # 3 экскаватора
            Z=2,  # 2 пункта разгрузки

            T_load=300.0,  # 300 секунд = 5 минут погрузка
            T_unload=180.0,  # 180 секунд = 3 минут разгрузка
            T_haul=900.0,  # 900 секунд = 15 минут движение груженым
            T_return=720.0,  # 720 секунд = 12 минут движение порожним

            cs2_load=0.5,
            cs2_unload=0.6,
            ca2_load=0.7,
            ca2_unload=0.8,

            Dur_work=28800.0,  # 28800 секунд = 8 часов работы
            Dur_rep=1800.0,  # 1800 секунд = 30 минут ремонтов
            Dur_idle=1200.0,  # 1200 секунд = 20 минут плановых простоев
            Dur_blast=900.0,  # 900 секунд = 15 минут ожидания взрывов
            Dur_lunch=2700.0,  # 2700 секунд = 45 минут обед
        )

        # Проверяем что все ключи присутствуют
        assert "lambda" in result
        assert "T_cycle" in result
        assert "N_required" in result

        # Проверяем разумность результатов
        assert result["lambda"] > 0
        assert result["T_cycle"] > 0
        assert result["N_required"] > 0

        # T_cycle должен быть суммой всех компонентов в секундах
        expected_min_cycle = 300 + 180 + 900 + 720  # T_load + T_unload + T_haul + T_return
        assert result["T_cycle"] > expected_min_cycle

    # Тесты для calculate_trucks_needed
    def test_calculate_trucks_needed_normal_case(self):
        """Нормальный случай расчета количества самосвалов (в секундах)"""
        result = TrucksNeededCalculator.calculate_trucks_needed(
            target_shovels_utilization=0.85,
            duration=28800.0,  # 8 часов в секундах

            shovels_quantity=3,
            unloads_quantity=2,

            mean_load_duration=300.0,  # 300 секунд = 5 минут
            variance_load_duration=2500.0,  # дисперсия 2500
            mean_unload_duration=180.0,  # 180 секунд = 3 минуты
            variance_unload_duration=900.0,  # дисперсия 900

            mean_moving_loaded_duration=900.0,  # 900 секунд = 15 минут
            mean_moving_empty_duration=720.0,  # 720 секунд = 12 минут

            mean_shovels_waiting_trucks_duration=60.0,  # 60 секунд = 1 минута
            variance_shovels_waiting_trucks_duration=400.0,  # дисперсия 400
            mean_unloads_waiting_trucks_duration=45.0,  # 45 секунд
            variance_unloads_waiting_trucks_duration=225.0,  # дисперсия 225

            shovels_repair_duration=1800.0,  # 1800 секунд = 30 минут
            shovels_planned_idle_duration=1200.0,  # 1200 секунд = 20 минут
            shovels_blast_waiting_duration=900.0,  # 900 секунд = 15 минут
            shovels_lunches_duration=2700.0,  # 2700 секунд = 45 минут
        )

        assert result is not None
        assert isinstance(result, float)
        assert result > 0

    def test_realistic_mining_operation_seconds(self):
        """Тест с реалистичными значениями"""
        # Типичные значения для карьера:
        # - Погрузка: 4-6 минут (240-360 секунд)
        # - Разгрузка: 2-4 минут (120-240 секунд)
        # - Движение груженым: 15-25 минут (900-1500 секунд)
        # - Движение порожним: 12-20 минут (720-1200 секунд)

        result = TrucksNeededCalculator.calculate_trucks_needed(
            target_shovels_utilization=0.88,
            duration=32400.0,  # 9-часовой рабочий день

            shovels_quantity=4,
            unloads_quantity=2,

            mean_load_duration=300.0,  # 5 минут
            variance_load_duration=3600.0,  # дисперсия 1 минуты^2
            mean_unload_duration=180.0,  # 3 минуты
            variance_unload_duration=900.0,  # дисперсия 30 секунд^2

            mean_moving_loaded_duration=1200.0,  # 20 минут
            mean_moving_empty_duration=960.0,  # 16 минут

            mean_shovels_waiting_trucks_duration=45.0,  # 45 секунд
            variance_shovels_waiting_trucks_duration=400.0,
            mean_unloads_waiting_trucks_duration=30.0,  # 30 секунд
            variance_unloads_waiting_trucks_duration=225.0,

            shovels_repair_duration=2700.0,  # 45 минут
            shovels_planned_idle_duration=1800.0,  # 30 минут
            shovels_blast_waiting_duration=1200.0,  # 20 минут
            shovels_lunches_duration=3600.0,  # 1 час
        )

        assert result is not None
        assert result > 0
        # Для 4 экскаваторов должно требоваться несколько самосвалов на экскаватор
        assert result >= 4

# endregion


# region Integration tests
class TestIntegration:
    """Интеграционные тесты полной цепочки"""

    def test_full_chain_integration(self):
        """Тест полной цепочки расчета"""
        # Подготовка данных статистики
        statistic_service = StatisticService()
        statistic_service.shovel_stats.load_durations = [300, 310, 290, 305, 295]
        statistic_service.unload_stats.unload_durations = [180, 170, 185, 175]
        statistic_service.truck_stats.moving_loaded_duration = [900, 880, 920]
        statistic_service.truck_stats.moving_empty_duration = [720, 700, 740]
        statistic_service.shovel_stats.truck_arrival_waiting_durations = [30, 45, 25]
        statistic_service.unload_stats.truck_arrival_waiting_durations = [20, 15, 25]
        statistic_service.shovel_stats.totals.repairs_duration = 1200
        statistic_service.shovel_stats.totals.planned_idles_duration = 1800
        statistic_service.shovel_stats.totals.blast_waiting_duration = 900
        statistic_service.shovel_stats.totals.lunches_duration = 3600

        with patch('app.sim_engine.core.simulations.utils.dependency_resolver.DependencyResolver.env') as mock_dr_env, \
                patch('app.sim_engine.core.simulations.utils.helpers.sim_duration') as mock_sim_duration:
            mock_env = Mock()
            mock_sim_data = Mock()
            mock_sim_data.shovels = {1: Mock(), 2: Mock()}
            mock_sim_data.unloads = {1: Mock()}
            mock_sim_data.lunch_times = []
            mock_env.sim_data = mock_sim_data
            mock_env.sim_data.duration = 28800.0

            mock_dr_env.return_value = mock_env

            # Вызываем полную цепочку
            trucks_needed = statistic_service.calculate_trucks_needed(0.85)
            summary = statistic_service.calculate_summary(
                target_shovels_utilization=0.85,
                trucks_quantity=8,
                trips_quantity=120,
                weight_total=60000.0
            )

            assert summary['trucks_needed'] == int(round(trucks_needed))
            assert summary['performance_improvement'] == float(2000)

# endregion