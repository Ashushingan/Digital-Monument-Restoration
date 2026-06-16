const express = require('express');
const router = express.Router();
const { v4: uuidv4 } = require('uuid');
const ImageJob = require('../models/ImageJob');
const { restorationQueue } = require('../queues/restorationQueue');
const logger = require('../utils/logger');

/**
 * POST /api/process
 * Create a restoration job and push to queue.
 *
 * Body:
 *   { original_url }                              → Monument mode
 *   { original_url, object_type, damage_hint }   → Object Demo mode
 *
 * Returns: { success, job_id, status, mode }
 */
router.post('/', async (req, res, next) => {
  try {
    const { original_url, object_type, damage_hint } = req.body;

    if (!original_url) {
      return res.status(400).json({
        success: false,
        error: 'original_url is required',
      });
    }

    const isObjectMode = Boolean(object_type);
    const job_id = uuidv4();

    // Persist to MongoDB
    const jobData = {
      job_id,
      original_url,
      status: 'pending',
    };
    if (isObjectMode) {
      jobData.object_type = object_type;
      if (damage_hint) jobData.damage_hint = damage_hint;
    }

    await ImageJob.create(jobData);
    logger.info(`Job created: ${job_id} [mode: ${isObjectMode ? 'object' : 'monument'}]`);

    // Push to BullMQ — include object fields so the worker can forward them
    await restorationQueue.add(
      isObjectMode ? 'restore-object' : 'restore-monument',
      {
        job_id,
        original_url,
        ...(isObjectMode && { object_type, damage_hint }),
      },
      {
        jobId: job_id,
        attempts: 3,
        backoff: { type: 'exponential', delay: 5000 },
        removeOnComplete: { age: 3600, count: 100 },
        removeOnFail:    { age: 86400 },
      }
    );

    logger.info(`Job queued: ${job_id}`);

    res.status(201).json({
      success: true,
      job_id,
      status: 'pending',
      mode: isObjectMode ? 'object' : 'monument',
      message: 'Restoration job has been queued for processing',
    });
  } catch (error) {
    logger.error('Failed to create processing job:', error);
    next(error);
  }
});

module.exports = router;
