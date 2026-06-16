require('dotenv').config({ path: require('path').join(__dirname, '../../.env') });

const { Worker } = require('bullmq');
const { redisConnection } = require('../config/redis');
const { QUEUE_NAME } = require('./restorationQueue');
const ImageJob = require('../models/ImageJob');
const { processRestoration } = require('../services/aiService');
const logger = require('../utils/logger');
const mongoose = require('mongoose');

// Connect to MongoDB for the worker process
const connectDB = require('../config/db');

const MAX_RETRIES = 3;

const startWorker = async () => {
  await connectDB();

  const worker = new Worker(
    QUEUE_NAME,
    async (job) => {
      const { job_id, original_url, object_type, damage_hint } = job.data;
      const startTime = Date.now();

      logger.info(`Worker processing job: ${job_id} (attempt ${job.attemptsMade + 1})`);

      try {
        // Update status to processing
        await ImageJob.findOneAndUpdate(
          { job_id },
          {
            status: 'processing',
            updated_at: new Date(),
          }
        );

        // Call AI service
        const result = await processRestoration(original_url, job_id, object_type, damage_hint);

        const processingTime = Date.now() - startTime;

        // Update job with results
        await ImageJob.findOneAndUpdate(
          { job_id },
          {
            mask_url: result.mask_url,
            restored_url: result.restored_url,
            style: result.style,
            confidence: result.confidence,
            status: 'completed',
            processing_time_ms: processingTime,
            updated_at: new Date(),
          }
        );

        logger.info(`Job completed: ${job_id} in ${processingTime}ms`);
        return result;
      } catch (error) {
        logger.error(`Job failed: ${job_id} - ${error.message}`);

        const updateData = {
          retry_count: job.attemptsMade + 1,
          error_message: error.message,
          updated_at: new Date(),
        };

        // Mark as failed if max retries exhausted
        if (job.attemptsMade + 1 >= MAX_RETRIES) {
          updateData.status = 'failed';
          logger.error(`Job permanently failed after ${MAX_RETRIES} attempts: ${job_id}`);
        }

        await ImageJob.findOneAndUpdate({ job_id }, updateData);
        throw error; // Re-throw for BullMQ retry mechanism
      }
    },
    {
      connection: redisConnection,
      concurrency: 1, // Process one job at a time (CPU-bound)
      limiter: {
        max: 2,
        duration: 60000, // Max 2 jobs per minute
      },
    }
  );

  worker.on('completed', (job) => {
    logger.info(`Worker: Job ${job.id} completed successfully`);
  });

  worker.on('failed', (job, err) => {
    logger.error(`Worker: Job ${job?.id} failed: ${err.message}`);
  });

  worker.on('error', (err) => {
    logger.error('Worker error:', err);
  });

  logger.info(`Worker started for queue "${QUEUE_NAME}" with concurrency=1`);
  return worker;
};

// Start the worker
startWorker().catch((err) => {
  logger.error('Failed to start worker:', err);
  process.exit(1);
});
