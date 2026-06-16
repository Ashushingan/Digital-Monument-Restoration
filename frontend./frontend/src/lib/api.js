import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Upload an image to the backend → Cloudinary
 * @param {File} file - Image file
 * @returns {{ success, original_url, public_id }}
 */
export const uploadImage = async (file) => {
  const formData = new FormData();
  formData.append('image', file);

  const response = await api.post('/api/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 30000,
  });
  return response.data;
};

/**
 * Create a restoration processing job
 * @param {string} original_url - Cloudinary URL
 * @param {string} object_type - Optional object type for demo mode
 * @param {string} damage_hint - Optional damage hint for demo mode
 * @returns {{ success, job_id, status }}
 */
export const processImage = async (original_url, object_type, damage_hint) => {
  const payload = { original_url };
  if (object_type) payload.object_type = object_type;
  if (damage_hint) payload.damage_hint = damage_hint;
  const response = await api.post('/api/process', payload);
  return response.data;
};

/**
 * Get job status (for polling)
 * @param {string} jobId
 * @returns {{ success, job_id, status }}
 */
export const getStatus = async (jobId) => {
  const response = await api.get(`/api/status/${jobId}`);
  return response.data;
};

/**
 * Get full job result
 * @param {string} jobId
 * @returns {{ success, data: { job_id, original_url, mask_url, restored_url, style, confidence, status } }}
 */
export const getResult = async (jobId) => {
  const response = await api.get(`/api/result/${jobId}`);
  return response.data;
};

export default api;
