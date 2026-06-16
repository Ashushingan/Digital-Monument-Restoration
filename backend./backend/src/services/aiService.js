const axios = require('axios');
const logger = require('../utils/logger');

const AI_SERVICE_URL = process.env.AI_SERVICE_URL || 'http://localhost:8000';

// Axios client configured for long-running AI requests
const aiClient = axios.create({
  baseURL: AI_SERVICE_URL,
  timeout: 900000, // 15 minutes for CPU inference
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Send an image to the AI service for restoration
 * @param {string} image_url - Cloudinary URL of the original image
 * @param {string} job_id - Unique job identifier
 * @returns {Object} - { mask_url, restored_url, style, confidence }
 */
const processRestoration = async (image_url, job_id, object_type = null, damage_hint = null) => {
  try {
    logger.info(`Sending restoration request to AI service for job ${job_id}`);

    const payload = { image_url, job_id };
    if (object_type) payload.object_type = object_type;
    if (damage_hint) payload.damage_hint = damage_hint;

    const response = await aiClient.post('/restore', payload);

    logger.info(`AI service returned results for job ${job_id}`);
    return response.data;
  } catch (error) {
    if (error.response) {
      logger.error(`AI service error (${error.response.status}):`, error.response.data);
      throw new Error(`AI service error: ${error.response.data.detail || error.response.statusText}`);
    } else if (error.code === 'ECONNABORTED') {
      logger.error(`AI service timeout for job ${job_id}`);
      throw new Error('AI service request timed out');
    } else {
      logger.error(`AI service connection failed for job ${job_id}:`, error.message);
      throw new Error(`Cannot reach AI service: ${error.message}`);
    }
  }
};

/**
 * Health check for the AI service
 */
const checkAIServiceHealth = async () => {
  try {
    const response = await aiClient.get('/health', { timeout: 5000 });
    return response.data;
  } catch (error) {
    logger.warn('AI service health check failed:', error.message);
    return null;
  }
};

module.exports = { processRestoration, checkAIServiceHealth };
