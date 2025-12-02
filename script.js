// Основные переменные приложения
const svgElement = document.getElementById('svgViewer');
const svgContainer = document.getElementById('svgContainer');
const detectionCanvas = document.getElementById('detectionCanvas');
const ctx = detectionCanvas.getContext('2d');
const loadingElement = document.getElementById('loading');
const blockInfoElement = document.getElementById('blockInfo');
const totalBlocksElement = document.getElementById('totalBlocks');
const detectedBlocksElement = document.getElementById('detectedBlocks');
const zoomLevelElement = document.getElementById('zoomLevel');
const thresholdInput = document.getElementById('threshold');
const thresholdValue = document.getElementById('thresholdValue');
const minBlockSizeInput = document.getElementById('minBlockSize');

// Элементы панели деталей блока
const blockDetailsPanel = document.getElementById('blockDetailsPanel');
const closePanelBtn = document.getElementById('closePanelBtn');
const blockIdElement = document.getElementById('blockId');
const blockPositionElement = document.getElementById('blockPosition');
const blockSizeElement = document.getElementById('blockSize');
const blockAreaElement = document.getElementById('blockArea');
const blockDescriptionInput = document.getElementById('blockDescription');
const saveDescriptionBtn = document.getElementById('saveDescriptionBtn');
const saveStatusElement = document.getElementById('saveStatus');
const blockPreview = document.getElementById('blockPreview');

// Переменные для хранения данных о блоках
const blockData = new Map(); // Хранит дополнительные данные о блоках (описания и др.)
let selectedBlock = null;

// Переменные для управления состоянием
let scale = 1;
let viewBox = { x: 0, y: 0, width: 11650, height: 6360 };
let isDragging = false;
let startPoint = { x: 0, y: 0 };
let blocks = [];

// Инициализация приложения
function init() {
    setupEventListeners();
    updateCanvasSize();
    window.addEventListener('resize', updateCanvasSize);
    
    // Инициализация значений по умолчанию
    thresholdValue.textContent = thresholdInput.value;
    
    // Инициализация панели деталей блока
    initBlockDetailsPanel();
}

// Настройка обработчиков событий
function setupEventListeners() {
    // Кнопка загрузки файла
    const uploadBtn = document.getElementById('uploadBtn');
    const fileInput = document.getElementById('fileInput');
    
    console.log('Кнопка загрузки:', uploadBtn);
    console.log('Input файла:', fileInput);
    
    if (uploadBtn) {
        uploadBtn.addEventListener('click', () => {
            console.log('Клик по кнопке загрузки');
            if (fileInput) {
                fileInput.click();
            } else {
                console.error('fileInput не найден!');
            }
        });
    } else {
        console.error('uploadBtn не найден!');
    }

    // Обработка выбора файла
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
    }
    
    // Кнопка распознавания блоков
    document.getElementById('detectBtn').addEventListener('click', detectBlocks);
    
    // Управление масштабированием
    document.getElementById('zoomInBtn').addEventListener('click', () => zoom(1.2));
    document.getElementById('zoomOutBtn').addEventListener('click', () => zoom(0.8));
    document.getElementById('resetBtn').addEventListener('click', resetView);
    
    // Обработка жестов мыши для панорамирования
    svgContainer.addEventListener('mousedown', startPan);
    svgContainer.addEventListener('mousemove', pan);
    svgContainer.addEventListener('mouseup', endPan);
    svgContainer.addEventListener('mouseleave', endPan);
    
    // Обработка колесика мыши для масштабирования
    svgContainer.addEventListener('wheel', handleWheel, { passive: false });
    
    // Обновление порога при изменении ползунка
    thresholdInput.addEventListener('input', () => {
        thresholdValue.textContent = thresholdInput.value;
    });
    
    // Обработка клика по блоку
    detectionCanvas.addEventListener('click', handleBlockClick);
    
    // Обработка наведения на блок
    detectionCanvas.addEventListener('mousemove', handleBlockHover);
}

// Обработка выбора файла
async function handleFileSelect(event) {
    console.log('Выбор файла сработал');
    const file = event.target.files[0];
    console.log('Файл:', file);
    if (!file) {
        console.log('Файл не выбран');
        return;
    }
    
    showLoading();
    
    try {
        console.log('Начинаю чтение файла');
        const svgContent = await readFileAsText(file);
        console.log('Файл прочитан, длина:', svgContent.length);
        loadSVG(svgContent);
        document.getElementById('detectBtn').disabled = false;
    } catch (error) {
        console.error('Ошибка при загрузке файла:', error);
        alert('Не удалось загрузить файл. Пожалуйста, выберите корректный SVG файл.');
    } finally {
        hideLoading();
    }
}

// Чтение файла как текста
function readFileAsText(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = (e) => reject(e);
        reader.readAsText(file);
    });
}

// Загрузка SVG в контейнер
function loadSVG(svgContent) {
    // Очищаем предыдущий SVG
    while (svgElement.firstChild) {
        svgElement.removeChild(svgElement.firstChild);
    }
    
    // Устанавливаем новый SVG
    svgElement.innerHTML = svgContent;
    
    // Сбрасываем состояние
    blocks = [];
    selectedBlock = null;
    updateBlockCounters();
    
    // Устанавливаем viewBox, если он не задан
    if (!svgElement.viewBox.baseVal.width) {
        svgElement.setAttribute('viewBox', `0 0 ${viewBox.width} ${viewBox.height}`);
    } else {
        viewBox = {
            x: svgElement.viewBox.baseVal.x,
            y: svgElement.viewBox.baseVal.y,
            width: svgElement.viewBox.baseVal.width,
            height: svgElement.viewBox.baseVal.height
        };
    }
    
    // Обновляем размеры канваса
    updateCanvasSize();
}

// Обновление размеров канваса при изменении размера окна
function updateCanvasSize() {
    const rect = svgElement.getBoundingClientRect();
    detectionCanvas.width = rect.width;
    detectionCanvas.height = rect.height;
    
    // Перерисовываем выделения, если они есть
    if (blocks.length > 0) {
        drawDetections();
    }
}

// Инициализация панели деталей блока
function initBlockDetailsPanel() {
    // Закрытие панели
    closePanelBtn.addEventListener('click', () => {
        blockDetailsPanel.classList.remove('visible');
        selectedBlock = null;
        // Сбрасываем выделение на канвасе
        drawDetections();
    });
    
    // Сохранение описания блока (МОДУЛЬ 4: редактирование и сохранение)
    saveDescriptionBtn.addEventListener('click', saveBlockDescription);

    // МОДУЛЬ 3: генерация описания через API нейросети
    const generateDescriptionBtn = document.getElementById('generateDescriptionBtn');
    if (generateDescriptionBtn) {
        generateDescriptionBtn.addEventListener('click', generateBlockDescriptionFromAPI);
    }
    
    // Автосохранение при потере фокуса
    blockDescriptionInput.addEventListener('blur', saveBlockDescription);
    
    // Сохранение при нажатии Ctrl+Enter
    blockDescriptionInput.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            saveBlockDescription();
        }
    });
}

// МОДУЛЬ 4: Сохранение описания блока (редактирование + локальное хранилище)
function saveBlockDescription() {
    if (!selectedBlock) return;
    
    const blockId = blocks.indexOf(selectedBlock);
    if (blockId === -1) return;
    
    const description = blockDescriptionInput.value.trim();

    // Сохраняем описание в памяти JS
    if (!blockData.has(blockId)) {
        blockData.set(blockId, {});
    }
    
    const data = blockData.get(blockId);
    data.description = description;
    blockData.set(blockId, data);

    // МОДУЛЬ 4: сохраняем описание в localStorage, чтобы оно не терялось между перезапусками
    saveDescriptionToLocal(blockId, description);
    
    // Показываем статус сохранения
    showSaveStatus('Сохранено');
}

// Показ статуса сохранения (общий для ручного ввода и генерации нейросетью)
function showSaveStatus(message) {
    saveStatusElement.textContent = message;
    saveStatusElement.classList.add('visible');
    
    // Скрываем статус через 2 секунды
    setTimeout(() => {
        saveStatusElement.classList.remove('visible');
    }, 2000);
}

// Обновление информации о блоке в панели
function updateBlockDetails(block) {
    if (!block) return;
    
    const blockId = blocks.indexOf(block);
    if (blockId === -1) return;
    
    // Устанавливаем основные данные
    blockIdElement.textContent = blockId + 1;
    blockPositionElement.textContent = `${Math.round(block.x)}, ${Math.round(block.y)}`;
    blockSizeElement.textContent = `${Math.round(block.width)} × ${Math.round(block.height)} px`;
    blockAreaElement.textContent = `${block.area} px²`;
    
    // МОДУЛЬ 4: сначала пробуем взять описание из localStorage
    const storedDescription = loadDescriptionFromLocal(blockId);
    if (storedDescription) {
        blockDescriptionInput.value = storedDescription;
    } else {
        // Если в localStorage нет, используем данные из памяти JS
        const blockInfo = blockData.get(blockId) || {};
        blockDescriptionInput.value = blockInfo.description || '';
    }
    
    // Обновляем превью блока
    updateBlockPreview(block);
    
    // Показываем панель
    blockDetailsPanel.classList.add('visible');
}

// МОДУЛЬ 3: вызов API нейросети для автогенерации описания блока
async function generateBlockDescriptionFromAPI() {
    if (!selectedBlock) return;

    const blockId = blocks.indexOf(selectedBlock);
    if (blockId === -1) return;

    showSaveStatus('Запрос к нейросети...');

    try {
        // Здесь фронтенд обращается к сервису нейросети внутри Docker-сети
        // nginx.conf проксирует /api/ на сервис ai-service
        const response = await fetch('/api/generate-description', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                block_id: blockId + 1,
                // МОДУЛЬ 3: project_path и context используются как проектный контекст
                project_path: window.location.pathname, // placeholder, в реальной системе сюда можно подставить путь к проекту
                context: {
                    x: selectedBlock.x,
                    y: selectedBlock.y,
                    width: selectedBlock.width,
                    height: selectedBlock.height,
                    area: selectedBlock.area
                }
            })
        });

        if (!response.ok) {
            throw new Error('Ошибка ответа от сервиса нейросети');
        }

        const data = await response.json();

        if (!data || !data.description) {
            throw new Error('Пустой ответ от сервиса нейросети');
        }

        // МОДУЛЬ 3: здесь обрабатываем ответ API и вставляем текст в поле описания
        blockDescriptionInput.value = data.description;

        // Сохраняем результат как обычное описание (МОДУЛЬ 4: локальное сохранение)
        const description = data.description;
        if (!blockData.has(blockId)) {
            blockData.set(blockId, {});
        }
        const info = blockData.get(blockId);
        info.description = description;
        blockData.set(blockId, info);
        saveDescriptionToLocal(blockId, description);

        showSaveStatus('Описание сгенерировано нейросетью');
    } catch (error) {
        console.error('Ошибка при вызове нейросети:', error);
        showSaveStatus('Ошибка нейросети, проверьте логи');
    }
}

// МОДУЛЬ 4: функции работы с localStorage для описаний блоков
function saveDescriptionToLocal(blockId, description) {
    try {
        const all = JSON.parse(localStorage.getItem(LOCAL_STORAGE_KEY) || '{}');
        all[blockId] = description;
        localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(all));
    } catch (e) {
        console.warn('Не удалось сохранить описание в localStorage:', e);
    }
}

function loadDescriptionFromLocal(blockId) {
    try {
        const all = JSON.parse(localStorage.getItem(LOCAL_STORAGE_KEY) || '{}');
        return all[blockId] || '';
    } catch (e) {
        console.warn('Не удалось прочитать описание из localStorage:', e);
        return '';
    }
}

// Обновление превью блока
function updateBlockPreview(block) {
    if (!block) return;
    
    // Очищаем превью
    blockPreview.innerHTML = '';
    
    // Создаем канвас для превью
    const previewCanvas = document.createElement('canvas');
    const previewCtx = previewCanvas.getContext('2d');
    
    // Устанавливаем размеры превью
    const previewSize = 200;
    const scale = Math.min(
        previewSize / block.width,
        previewSize / block.height,
        1 // Не увеличивать маленькие блоки
    );
    
    const width = block.width * scale;
    const height = block.height * scale;
    
    previewCanvas.width = width;
    previewCanvas.height = height;
    
    // Рисуем превью блока
    previewCtx.fillStyle = '#f8f9fa';
    previewCtx.fillRect(0, 0, width, height);
    
    // Здесь можно добавить отрисовку содержимого блока
    // Пока просто рисуем прямоугольник
    previewCtx.strokeStyle = '#4a6fa5';
    previewCtx.lineWidth = 2;
    previewCtx.strokeRect(1, 1, width - 2, height - 2);
    
    // Добавляем текст с номером блока
    previewCtx.fillStyle = '#4a6fa5';
    previewCtx.font = 'bold 24px Arial';
    previewCtx.textAlign = 'center';
    previewCtx.textBaseline = 'middle';
    previewCtx.fillText(`Блок #${blocks.indexOf(block) + 1}`, width / 2, height / 2);
    
    blockPreview.appendChild(previewCanvas);
}

// Обработка клика по блоку
function handleBlockClick(event) {
    if (blocks.length === 0) return;
    
    const rect = detectionCanvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    
    // Масштабируем координаты обратно в систему координат SVG
    const svgX = (x / detectionCanvas.width) * viewBox.width + viewBox.x;
    const svgY = (y / detectionCanvas.height) * viewBox.height + viewBox.y;
    
    // Находим блок, по которому кликнули
    let clickedBlock = null;
    
    for (const block of blocks) {
        if (
            svgX >= block.x &&
            svgX <= block.x + block.width &&
            svgY >= block.y &&
            svgY <= block.y + block.height
        ) {
            clickedBlock = block;
            break;
        }
    }
    
    // Если кликнули по блоку, показываем детали
    if (clickedBlock) {
        selectedBlock = clickedBlock;
        updateBlockDetails(clickedBlock);
        
        // Прокручиваем к выбранному блоку
        scrollToBlock(clickedBlock);
        
        // Перерисовываем выделения
        drawDetections();
    }
}

// Функции для работы с масштабированием и панорамированием
function startPan(event) {
    if (event.button !== 0) return; // Только левая кнопка мыши
    
    isDragging = true;
    startPoint = { x: event.clientX, y: event.clientY };
    svgContainer.style.cursor = 'grabbing';
    event.preventDefault();
}

function pan(event) {
    if (!isDragging) return;
    
    const dx = (event.clientX - startPoint.x) * (viewBox.width / svgElement.clientWidth);
    const dy = (event.clientY - startPoint.y) * (viewBox.height / svgElement.clientHeight);
    
    viewBox.x -= dx;
    viewBox.y -= dy;
    
    updateViewBox();
    startPoint = { x: event.clientX, y: event.clientY };
}

function endPan() {
    isDragging = false;
    svgContainer.style.cursor = 'grab';
}

function handleWheel(event) {
    event.preventDefault();
    
    // Получаем позицию мыши относительно SVG
    const rect = svgElement.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;
    
    // Вычисляем координаты мыши в системе координат SVG
    const svgX = viewBox.x + (mouseX / rect.width) * viewBox.width;
    const svgY = viewBox.y + (mouseY / rect.height) * viewBox.height;
    
    // Определяем направление масштабирования
    const delta = event.deltaY < 0 ? 1.1 : 0.9;
    
    // Применяем масштабирование
    zoom(delta, svgX, svgY);
}

function zoom(factor, centerX, centerY) {
    // Если центр не указан, используем центр viewBox
    if (centerX === undefined || centerY === undefined) {
        centerX = viewBox.x + viewBox.width / 2;
        centerY = viewBox.y + viewBox.height / 2;
    }
    
    // Ограничиваем масштаб
    const newWidth = viewBox.width * factor;
    const newHeight = viewBox.height * factor;
    
    if (newWidth > viewBox.width * 10 || newWidth < viewBox.width / 10) {
        return; // Не масштабируем за пределы разумного
    }
    
    // Вычисляем новые координаты viewBox
    const newX = centerX - (centerX - viewBox.x) * factor;
    const newY = centerY - (centerY - viewBox.y) * factor;
    
    // Обновляем viewBox
    viewBox.x = newX;
    viewBox.y = newY;
    viewBox.width = newWidth;
    viewBox.height = newHeight;
    
    updateViewBox();
    
    // Обновляем отображение масштаба
    const baseWidth = 11650; // Базовая ширина SVG
    const currentScale = (baseWidth / viewBox.width) * 100;
    scale = currentScale / 100;
    zoomLevelElement.textContent = `${Math.round(currentScale)}%`;
    
    // Перерисовываем выделения
    if (blocks.length > 0) {
        drawDetections();
    }
}

function updateViewBox() {
    svgElement.setAttribute('viewBox', `${viewBox.x} ${viewBox.y} ${viewBox.width} ${viewBox.height}`);
}

function resetView() {
    viewBox = { x: 0, y: 0, width: 11650, height: 6360 };
    updateViewBox();
    zoom(1);
}

// Функции для работы с OpenCV.js
async function detectBlocks() {
    if (!window.cv) {
        alert('OpenCV.js не загружен. Пожалуйста, подождите...');
        return;
    }
    
    showLoading('Распознавание блоков...');
    
    try {
        // СНАЧАЛА ПРОБУЕМ НАЙТИ БЛОКИ ПРЯМО В SVG XML
        console.log('Попытка найти блоки в SVG XML...');
        const svgBlocks = findBlocksInSVG();
        
        if (svgBlocks.length > 0) {
            console.log(`Найдено блоков в SVG: ${svgBlocks.length}`);
            blocks = svgBlocks;
            drawDetections();
            updateBlockCounters();
            hideLoading();
            return;
        }
        
        console.log('Блоки в SVG не найдены, используем OpenCV...');
        
        // Если в SVG нет блоков, используем старый метод с OpenCV
        await detectBlocksWithOpenCV();
        
    } catch (error) {
        console.error('Ошибка при распознавании блоков:', error);
        alert('Произошла ошибка при распознавании блоков. Пожалуйста, проверьте консоль для подробностей.');
    } finally {
        hideLoading();
    }
}

// Старый метод с OpenCV
async function detectBlocksWithOpenCV() {
    // Создаем временный канвас для обработки
    const tempCanvas = document.createElement('canvas');
    const tempCtx = tempCanvas.getContext('2d');
    
    // Устанавливаем размеры временного канваса
    const width = svgElement.viewBox.baseVal.width;
    const height = svgElement.viewBox.baseVal.height;
    tempCanvas.width = width;
    tempCanvas.height = height;
    
    // Очищаем временный канвас
    tempCtx.clearRect(0, 0, width, height);
    
    // Создаем изображение из SVG
    const svgData = new XMLSerializer().serializeToString(svgElement);
    const img = new Image();
    
    await new Promise((resolve) => {
        img.onload = resolve;
        img.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svgData)));
    });
    
    // Рисуем SVG на временном канвасе
    tempCtx.drawImage(img, 0, 0, width, height);
    
    // Загружаем изображение в OpenCV
    const src = cv.imread(tempCanvas);
    const dst = new cv.Mat();
    const gray = new cv.Mat();
    const binary = new cv.Mat();
    const hierarchy = new cv.Mat();
    const contours = new cv.MatVector();
    
    try {
        // Преобразуем в оттенки серого
        cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
        
        // Для высококонтрастных изображений используем адаптивный порог
        const thresholdValue = parseInt(thresholdInput.value);
        
        // Сначала пробуем обычный порог
        cv.threshold(gray, binary, thresholdValue, 255, cv.THRESH_BINARY_INV + cv.THRESH_OTSU);
        
        // Если находим слишком много контуров, пробуем более строгий порог
        const contours1 = new cv.MatVector();
        const hierarchy1 = new cv.Mat();
        cv.findContours(binary, contours1, hierarchy1, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE);
        
        // Если контуров слишком много (>100), используем более строгий порог
        if (contours1.size() > 100) {
            console.log('Слишком много контуров, применяем строгий порог');
            cv.threshold(gray, binary, thresholdValue + 30, 255, cv.THRESH_BINARY_INV);
        }
        
        contours1.delete();
        hierarchy1.delete();
        
        // Находим контуры
        cv.findContours(binary, contours, hierarchy, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE);
        
        console.log(`Найдено контуров: ${contours.size()}`);
        
        // Очищаем предыдущие блоки
        blocks = [];
        const minBlockSize = parseInt(minBlockSizeInput.value) || 50;
        console.log(`Минимальный размер блока: ${minBlockSize}`);
        
        // Обрабатываем найденные контуры
        for (let i = 0; i < contours.size(); i++) {
            const contour = contours.get(i);
            const rect = cv.boundingRect(contour);
            
            // Пропускаем слишком маленькие блоки
            if (rect.width < minBlockSize && rect.height < minBlockSize) continue;
            
            // Дополнительная фильтрация: пропускаем слишком вытянутые контуры (не квадраты/прямоугольники)
            const aspectRatio = rect.width / rect.height;
            if (aspectRatio > 5 || aspectRatio < 0.2) continue; // Пропускаем слишком вытянутые
            
            // Фильтрация по площади - минимальная площадь
            const minArea = minBlockSize * minBlockSize;
            if (rect.width * rect.height < minArea) continue;
            
            // Добавляем блок в массив
            blocks.push({
                x: rect.x,
                y: rect.y,
                width: rect.width,
                height: rect.height,
                area: rect.width * rect.height
            });
        }
        
        console.log(`Отфильтровано блоков: ${blocks.length}`);
        
        // Сортируем блоки по размеру (от большего к меньшему)
        blocks.sort((a, b) => b.area - a.area);
        
        // Отрисовываем обнаруженные блоки
        drawDetections();
        updateBlockCounters();
        
    } finally {
        // Освобождаем ресурсы
        src.delete();
        dst.delete();
        gray.delete();
        binary.delete();
        hierarchy.delete();
        contours.delete();
    }
}

// Поиск блоков прямо в SVG XML
function findBlocksInSVG() {
    const svgBlocks = [];
    
    // Ищем прямоугольники (rect) с учётом вложенных трансформаций
    const rectElements = svgElement.querySelectorAll('rect');
    console.log(`Найдено rect элементов в SVG: ${rectElements.length}`);
    
    rectElements.forEach((rect, index) => {
        const x = parseFloat(rect.getAttribute('x')) || 0;
        const y = parseFloat(rect.getAttribute('y')) || 0;
        const width = parseFloat(rect.getAttribute('width')) || 0;
        const height = parseFloat(rect.getAttribute('height')) || 0;
        const fill = rect.getAttribute('fill');
        
        // Пропускаем слишком маленькие элементы
        if (width < 50 || height < 50) return;
        
        // Пропускаем элементы без заливки (возможно, это рамки)
        if (!fill || fill === 'none' || fill === 'transparent') return;
        
        // Получаем все трансформации от родительских элементов
        let finalX = x;
        let finalY = y;
        let currentElement = rect.parentElement;
        
        console.log(`Анализ блока ${index + 1}:`);
        console.log(`  Исходные координаты: x=${x}, y=${y}`);
        console.log(`  Родительский элемент:`, currentElement.tagName, currentElement.getAttribute('transform'));
        console.log(`  Трансформация самого rect:`, rect.getAttribute('transform'));
        
        // СНАЧАЛА применяем трансформацию самого элемента
        const rectTransform = rect.getAttribute('transform');
        if (rectTransform && rectTransform.includes('translate')) {
            // Парсим оба формата: translate(x, y) и translate(x y)
            const match = rectTransform.match(/translate\(([^,)]+)\s+([^)]+)\)|translate\(([^,]+),\s*([^)]+)\)/);
            if (match) {
                const tx = parseFloat(match[1] || match[3]);
                const ty = parseFloat(match[2] || match[4]);
                finalX += tx;
                finalY += ty;
                console.log(`    Применяем трансформацию rect: tx=${tx}, ty=${ty}, итоговые координаты: x=${finalX}, y=${finalY}`);
            }
        }
        
        // ПОТОМ поднимаемся по иерархии и собираем трансформации родителей
        while (currentElement && currentElement !== svgElement) {
            const transform = currentElement.getAttribute('transform');
            console.log(`    Проверка элемента ${currentElement.tagName}: transform="${transform}"`);
            
            if (transform && transform.includes('translate')) {
                const match = transform.match(/translate\(([^,]+),\s*([^)]+)\)/);
                if (match) {
                    const tx = parseFloat(match[1]);
                    const ty = parseFloat(match[2]);
                    finalX += tx;
                    finalY += ty;
                    console.log(`    Применяем трансформацию родителя: tx=${tx}, ty=${ty}, итоговые координаты: x=${finalX}, y=${finalY}`);
                }
            }
            currentElement = currentElement.parentElement;
        }
        
        svgBlocks.push({
            x: finalX,
            y: finalY,
            width: width,
            height: height,
            area: width * height,
            element: rect,
            type: 'rect',
            fill: fill
        });
        
        console.log(`Rect блок ${index + 1}: x=${finalX}, y=${finalY}, w=${width}, h=${height}, fill=${fill}`);
    });
    
    // Ищем группы (g) с трансформацией - могут содержать блоки
    const groupElements = svgElement.querySelectorAll('g[transform]');
    console.log(`Найдено групп с трансформацией: ${groupElements.length}`);
    
    groupElements.forEach((group, index) => {
        const transform = group.getAttribute('transform');
        const rects = group.querySelectorAll('rect');
        
        if (rects.length > 0) {
            console.log(`Группа ${index + 1}: ${rects.length} прямоугольников, transform=${transform}`);
            
            rects.forEach((rect) => {
                const x = parseFloat(rect.getAttribute('x')) || 0;
                const y = parseFloat(rect.getAttribute('y')) || 0;
                const width = parseFloat(rect.getAttribute('width')) || 0;
                const height = parseFloat(rect.getAttribute('height')) || 0;
                const fill = rect.getAttribute('fill');
                
                if (width < 50 || height < 50) return;
                if (!fill || fill === 'none' || fill === 'transparent') return;
                
                // Применяем трансформацию группы
                let finalX = x;
                let finalY = y;
                if (transform.includes('translate')) {
                    const match = transform.match(/translate\(([^,]+),\s*([^)]+)\)/);
                    if (match) {
                        finalX += parseFloat(match[1]);
                        finalY += parseFloat(match[2]);
                    }
                }
                
                svgBlocks.push({
                    x: finalX,
                    y: finalY,
                    width: width,
                    height: height,
                    area: width * height,
                    element: rect,
                    type: 'group_rect',
                    fill: fill
                });
            });
        }
    });
    
    return svgBlocks;
}

// Отрисовка обнаруженных блоков
function drawDetections() {
    // Очищаем канвас
    ctx.clearRect(0, 0, detectionCanvas.width, detectionCanvas.height);
    
    if (blocks.length === 0) return;
    
    // Получаем текущие размеры SVG
    const svgRect = svgElement.getBoundingClientRect();
    const svgWidth = svgRect.width;
    const svgHeight = svgRect.height;
    
    // Масштабируем координаты блоков под текущий viewBox
    const scaleX = svgWidth / viewBox.width;
    const scaleY = svgHeight / viewBox.height;
    
    // Рисуем каждый блок
    blocks.forEach(block => {
        // Вычисляем координаты блока на канвасе
        const x = (block.x - viewBox.x) * scaleX;
        const y = (block.y - viewBox.y) * scaleY;
        const width = block.width * scaleX;
        const height = block.height * scaleY;
        
        // Проверяем, является ли блок выбранным
        const isSelected = selectedBlock === block;
        
        // Устанавливаем стиль рисования
        if (isSelected) {
            ctx.strokeStyle = '#4caf50';
            ctx.fillStyle = 'rgba(255, 107, 107, 0.3)';
            ctx.lineWidth = 3 / Math.min(scaleX, scaleY);
        } else {
            ctx.strokeStyle = '#ff6b6b';
            ctx.fillStyle = 'rgba(255, 107, 107, 0.1)';
            ctx.lineWidth = 2 / Math.min(scaleX, scaleY);
        }
        
        // Рисуем прямоугольник
        ctx.beginPath();
        ctx.rect(x, y, width, height);
        ctx.fill();
        ctx.stroke();
        
        // Добавляем номер блока в углу
        if (width > 30 && height > 30) {
            const blockId = blocks.indexOf(block) + 1;
            ctx.fillStyle = isSelected ? '#4caf50' : '#ff6b6b';
            ctx.font = `bold ${Math.max(10, 12 / Math.min(scaleX, scaleY))}px Arial`;
            ctx.textBaseline = 'top';
            ctx.fillText(blockId.toString(), x + 5, y + 5);
        }
    });
}

// Обработка наведения на блок
let hoveredBlock = null;

function handleBlockHover(event) {
    if (blocks.length === 0) return;
    
    const rect = detectionCanvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    
    // Масштабируем координаты обратно в систему координат SVG
    const svgX = (x / detectionCanvas.width) * viewBox.width + viewBox.x;
    const svgY = (y / detectionCanvas.height) * viewBox.height + viewBox.y;
    
    // Проверяем, находится ли курсор над каким-либо блоком
    let newHoveredBlock = null;
    
    for (const block of blocks) {
        if (
            svgX >= block.x &&
            svgX <= block.x + block.width &&
            svgY >= block.y &&
            svgY <= block.y + block.height
        ) {
            newHoveredBlock = block;
            break;
        }
    }
    
    // Если ховер изменился, перерисовываем
    if (hoveredBlock !== newHoveredBlock) {
        hoveredBlock = newHoveredBlock;
        drawDetections();
    }
    
    // Обновляем стиль курсора
    detectionCanvas.style.cursor = hoveredBlock ? 'pointer' : 'default';
    
    // Показываем информацию о блоке в боковой панели, если панель деталей не открыта
    if (!blockDetailsPanel.classList.contains('visible') && hoveredBlock) {
        blockInfoElement.innerHTML = `
            <p><strong>Блок #${blocks.indexOf(hoveredBlock) + 1}</strong></p>
            <p>X: ${Math.round(hoveredBlock.x)}</p>
            <p>Y: ${Math.round(hoveredBlock.y)}</p>
            <p>Ширина: ${Math.round(hoveredBlock.width)}</p>
            <p>Высота: ${Math.round(hoveredBlock.height)}</p>
            <p>Площадь: ${hoveredBlock.area} px²</p>
            <p><em>Кликните для просмотра деталей</em></p>
        `;
    } else if (!blockDetailsPanel.classList.contains('visible')) {
        blockInfoElement.innerHTML = '<p>Наведите на блок для информации</p>';
    }
}

// Выбор блока
function selectBlock(block) {
    selectedBlock = block;
    
    // Обновляем информацию о блоке в панели деталей
    updateBlockDetails(block);
    
    // Прокручиваем к выбранному блоку
    scrollToBlock(block);
    
    // Перерисовываем выделения
    drawDetections();
}

// Прокрутка к выбранному блоку
function scrollToBlock(block) {
    // Вычисляем центр блока в координатах viewBox
    const centerX = block.x + block.width / 2;
    const centerY = block.y + block.height / 2;
    
    // Вычисляем новые координаты viewBox для центрирования блока
    const newX = centerX - viewBox.width / 2;
    const newY = centerY - viewBox.height / 2;
    
    // Плавная анимация перехода
    const duration = 500; // Длительность анимации в мс
    const startTime = performance.now();
    const startX = viewBox.x;
    const startY = viewBox.y;
    
    function animate(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Плавное изменение координат
        viewBox.x = startX + (newX - startX) * easeInOutCubic(progress);
        viewBox.y = startY + (newY - startY) * easeInOutCubic(progress);
        
        updateViewBox();
        
        // Перерисовываем выделения
        if (blocks.length > 0) {
            drawDetections();
        }
        
        if (progress < 1) {
            requestAnimationFrame(animate);
        }
    }
    
    requestAnimationFrame(animate);
}

// Функция плавности анимации
function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : (t - 1) * (2 * t - 2) * (2 * t - 2) + 1;
}

// Обновление счетчиков блоков
function updateBlockCounters() {
    totalBlocksElement.textContent = blocks.length;
    detectedBlocksElement.textContent = blocks.length;
}

// Вспомогательные функции
function showLoading(message = 'Загрузка...') {
    loadingElement.querySelector('p').textContent = message;
    loadingElement.classList.add('active');
}

function hideLoading() {
    loadingElement.classList.remove('active');
}

// Инициализация при загрузке страницы
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}

// Функция, вызываемая при загрузке OpenCV.js
function onOpenCvReady() {
    console.log('OpenCV.js загружен');
    document.getElementById('detectBtn').disabled = false;
}
