const express = require('express');
const router = express.Router();
const ImageJob = require('../models/ImageJob');
const logger = require('../utils/logger');

/**
 * GET /api/status/:id
 * Get the current status of a restoration job
 * Returns: { success, job_id, status, created_at }
 */
router.get('/:id', async (req, res, next) => {
  try {
    const { id } = req.params;

    const job = await ImageJob.findOne({ job_id: id }).select(
      'job_id status retry_count created_at updated_at'
    );

    if (!job) {
      return res.status(404).json({
        success: false,
        error: `Job not found: ${id}`,
      });
    }

    logger.info(`Status check for job ${id}: ${job.status}`);

    res.status(200).json({
      success: true,
      job_id: job.job_id,
      status: job.status,
      retry_count: job.retry_count,
      created_at: job.created_at,
      updated_at: job.updated_at,
    });
  } catch (error) {
    logger.error(`Failed to get status for job ${req.params.id}:`, error);
    next(error);
  }
});

module.exports = router;
