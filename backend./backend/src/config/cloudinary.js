const cloudinary = require('cloudinary').v2;
const logger = require('../utils/logger');

cloudinary.config({
  cloud_name: process.env.CLOUDINARY_CLOUD_NAME,
  api_key: process.env.CLOUDINARY_API_KEY,
  api_secret: process.env.CLOUDINARY_API_SECRET,
});

// Verify configuration on startup
const verifyCloudinaryConfig = async () => {
  try {
    if (
      !process.env.CLOUDINARY_CLOUD_NAME ||
      !process.env.CLOUDINARY_API_KEY ||
      !process.env.CLOUDINARY_API_SECRET
    ) {
      logger.warn('Cloudinary credentials are not fully configured. Image uploads will fail.');
      return false;
    }
    logger.info('Cloudinary configured successfully');
    return true;
  } catch (error) {
    logger.error('Cloudinary configuration error:', error);
    return false;
  }
};

module.exports = { cloudinary, verifyCloudinaryConfig };
