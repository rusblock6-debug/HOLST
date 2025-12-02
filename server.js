const express = require('express');
const path = require('path');
const cors = require('cors');
const morgan = require('morgan');

// Создаем экземпляр приложения
const app = express();
const PORT = process.env.PORT || 3000;

// Настройка middleware
app.use(cors());
app.use(morgan('dev'));
app.use(express.static(path.join(__dirname)));
app.use(express.json({ limit: '50mb' }));
app.use(express.urlencoded({ extended: true, limit: '50mb' }));

// Маршрут для главной страницы
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'index.html'));
});

// Маршрут для загрузки SVG файлов
app.post('/api/upload', (req, res) => {
    // В реальном приложении здесь была бы обработка загрузки файлов
    res.status(200).json({ message: 'Файл успешно загружен' });
});

// Обработка ошибок 404
app.use((req, res) => {
    res.status(404).send('Страница не найдена');
});

// Обработка глобальных ошибок
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).send('Что-то пошло не так!');
});

// Запуск сервера
app.listen(PORT, () => {
    console.log(`Сервер запущен на порту ${PORT}`);
    console.log(`Откройте в браузере: http://localhost:${PORT}`);
});

module.exports = app;
