const { Queue } = require('bullmq');
const { redisConnection } = require('../config/redis');
const logger = require('../utils/logger');

const QUEUE_NAME = 'monument-restoration';

const restorationQueue = new Queue(QUEUE_NAME, {
  connection: redisConnection,
  defaultJobOptions: {
    attempts: 3,
    backoff: {
      type: 'exponential',
      delay: 5000,
    },
  },
});

restorationQueue.on('error', (err) => {
  logger.error('Queue error:', err);
});

logger.info(`Restoration queue "${QUEUE_NAME}" initialized`);

module.exports = { restorationQueue, QUEUE_NAME };
