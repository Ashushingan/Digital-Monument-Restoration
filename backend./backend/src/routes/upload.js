const express = require('express');
const router = express.Router();
const upload = require('../middleware/multerConfig');
const { cloudinary } = require('../config/cloudinary');
const logger = require('../utils/logger');

/**
 * POST /api/upload
 * Upload an image to Cloudinary
 * Returns: { success, original_url, public_id }
 */
router.post('/', upload.single('image'), async (req, res, next) => {
  try {
    if (!req.file) {
      return res.status(400).json({
        success: false,
        error: 'No image file provided. Please upload a JPG or PNG image.',
      });
    }

    logger.info(`Uploading image: ${req.file.originalname} (${req.file.size} bytes)`);

    // Upload buffer to Cloudinary
    const uploadResult = await new Promise((resolve, reject) => {
      const uploadStream = cloudinary.uploader.upload_stream(
        {
          folder: 'monument-restoration/originals',
          resource_type: 'image',
          format: 'png',
          transformation: [
            { quality: 'auto:best' },
          ],
        },
        (error, result) => {
          if (error) reject(error);
          else resolve(result);
        }
      );
      uploadStream.end(req.file.buffer);
    });

    logger.info(`Image uploaded to Cloudinary: ${uploadResult.public_id}`);

    res.status(200).json({
      success: true,
      original_url: uploadResult.secure_url,
      public_id: uploadResult.public_id,
    });
  } catch (error) {
    logger.error('Upload failed:', error);
    next(error);
  }
});

module.exports = router;
