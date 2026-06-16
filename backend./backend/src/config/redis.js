const Redis = require('ioredis');
const logger = require('../utils/logger');

const redisConnection = {
  host: process.env.REDIS_HOST || 'localhost',
  port: parseInt(process.env.REDIS_PORT, 10) || 6379,
  maxRetriesPerRequest: null, // Required by BullMQ
  retryStrategy: (times) => {
    const delay = Math.min(times * 500, 5000);
    logger.warn(`Redis reconnecting... attempt ${times}, delay ${delay}ms`);
    return delay;
  },
};

const createRedisClient = () => {
  const client = new Redis(redisConnection);

  client.on('connect', () => {
    logger.info(`Redis connected: ${redisConnection.host}:${redisConnection.port}`);
  });

  client.on('error', (err) => {
    logger.error('Redis connection error:', err.message);
  });

  client.on('close', () => {
    logger.warn('Redis connection closed');
  });

  return client;
};

module.exports = { redisConnection, createRedisClient };
