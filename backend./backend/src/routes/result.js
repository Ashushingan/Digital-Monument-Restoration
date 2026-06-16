const express = require('express');
const router = express.Router();
const ImageJob = require('../models/ImageJob');
const logger = require('../utils/logger');

/**
 * GET /api/result/:id
 * Get the full result of a completed restoration job
 * Returns: { success, data: { job_id, original_url, mask_url, restored_url, style, confidence, status, ... } }
 */
router.get('/:id', async (req, res, next) => {
  try {
    const { id } = req.params;

    const job = await ImageJob.findOne({ job_id: id });

    if (!job) {
      return res.status(404).json({
        success: false,
        error: `Job not found: ${id}`,
      });
    }

    logger.info(`Result fetch for job ${id}: status=${job.status}`);

    res.status(200).json({
      success: true,
      data: {
        job_id: job.job_id,
        original_url: job.original_url,
        mask_url: job.mask_url,
        restored_url: job.restored_url,
        style: job.style,
        confidence: job.confidence,
        status: job.status,
        error_message: job.error_message,
        processing_time_ms: job.processing_time_ms,
        created_at: job.created_at,
        updated_at: job.updated_at,
      },
    });
  } catch (error) {
    logger.error(`Failed to get result for job ${req.params.id}:`, error);
    next(error);
  }
});

module.exports = router;
