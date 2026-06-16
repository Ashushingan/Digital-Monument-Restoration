const mongoose = require('mongoose');

const imageJobSchema = new mongoose.Schema(
  {
    job_id: {
      type: String,
      required: true,
      unique: true,
      index: true,
    },
    original_url: {
      type: String,
      required: true,
    },
    // Object demo-mode fields
    object_type: {
      type: String,
      default: null,
    },
    damage_hint: {
      type: String,
      default: null,
    },
    mask_url: {
      type: String,
      default: null,
    },
    restored_url: {
      type: String,
      default: null,
    },
    style: {
      type: String,
      default: null,
    },
    confidence: {
      type: Number,
      default: null,
      min: 0,
      max: 1,
    },
    status: {
      type: String,
      enum: ['pending', 'processing', 'completed', 'failed'],
      default: 'pending',
      index: true,
    },
    error_message: {
      type: String,
      default: null,
    },
    retry_count: {
      type: Number,
      default: 0,
    },
    processing_time_ms: {
      type: Number,
      default: null,
    },
    created_at: {
      type: Date,
      default: Date.now,
    },
    updated_at: {
      type: Date,
      default: Date.now,
    },
  },
  {
    timestamps: { createdAt: 'created_at', updatedAt: 'updated_at' },
    toJSON: { virtuals: true },
    toObject: { virtuals: true },
  }
);

// Index for efficient status polling
imageJobSchema.index({ status: 1, created_at: -1 });

const ImageJob = mongoose.model('ImageJob', imageJobSchema);

module.exports = ImageJob;
