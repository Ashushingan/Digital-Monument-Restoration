require('dotenv').config();

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const connectDB = require('./config/db');
const { verifyCloudinaryConfig } = require('./config/cloudinary');
const { checkAIServiceHealth } = require('./services/aiService');
const errorHandler = require('./middleware/errorHandler');
const logger = require('./utils/logger');

// Import routes
const uploadRoutes = require('./routes/upload');
const processRoutes = require('./routes/process');
const statusRoutes = require('./routes/status');
const resultRoutes = require('./routes/result');

const app = express();
const PORT = process.env.PORT || 5000;

// ─── Security & Parsing Middleware ───────────────────────────
app.use(helmet({
  crossOriginResourcePolicy: { policy: 'cross-origin' },
}));
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:3000',
  methods: ['GET', 'POST'],
  allowedHeaders: ['Content-Type', 'Authorization'],
}));
app.use(express.json({ limit: '1mb' }));
app.use(express.urlencoded({ extended: true }));

// ─── Request Logging ─────────────────────────────────────────
app.use(morgan('combined', {
  stream: { write: (message) => logger.info(message.trim()) },
}));

// ─── Routes ──────────────────────────────────────────────────
app.use('/api/upload', uploadRoutes);
app.use('/api/process', processRoutes);
app.use('/api/status', statusRoutes);
app.use('/api/result', resultRoutes);

// ─── Health Check ────────────────────────────────────────────
app.get('/health', async (req, res) => {
  const aiHealth = await checkAIServiceHealth();
  res.status(200).json({
    status: 'ok',
    service: 'monument-restoration-backend',
    timestamp: new Date().toISOString(),
    dependencies: {
      ai_service: aiHealth ? 'healthy' : 'unreachable',
    },
  });
});

// ─── 404 Handler ─────────────────────────────────────────────
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: `Route not found: ${req.method} ${req.path}`,
  });
});

// ─── Error Handler ───────────────────────────────────────────
app.use(errorHandler);

// ─── Start Server ────────────────────────────────────────────
const startServer = async () => {
  try {
    // Connect to MongoDB
    await connectDB();

    // Verify Cloudinary
    await verifyCloudinaryConfig();

    // Start listening
    app.listen(PORT, () => {
      logger.info(`🚀 Backend server running on port ${PORT}`);
      logger.info(`   Health: http://localhost:${PORT}/health`);
      logger.info(`   Upload: POST http://localhost:${PORT}/api/upload`);
      logger.info(`   Process: POST http://localhost:${PORT}/api/process`);
      logger.info(`   Status: GET http://localhost:${PORT}/api/status/:id`);
      logger.info(`   Result: GET http://localhost:${PORT}/api/result/:id`);
    });
  } catch (error) {
    logger.error('Failed to start server:', error);
    process.exit(1);
  }
};

startServer();

module.exports = app;
