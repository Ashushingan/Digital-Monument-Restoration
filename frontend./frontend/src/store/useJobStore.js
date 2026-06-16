import { create } from 'zustand';

const useJobStore = create((set) => ({
  // State
  jobId: null,
  status: null,
  result: null,
  originalUrl: null,
  uploadedFile: null,
  error: null,
  isUploading: false,

  // Actions
  setJobId: (jobId) => set({ jobId }),
  setStatus: (status) => set({ status }),
  setResult: (result) => set({ result }),
  setOriginalUrl: (originalUrl) => set({ originalUrl }),
  setUploadedFile: (uploadedFile) => set({ uploadedFile }),
  setError: (error) => set({ error }),
  setIsUploading: (isUploading) => set({ isUploading }),

  // Reset
  reset: () =>
    set({
      jobId: null,
      status: null,
      result: null,
      originalUrl: null,
      uploadedFile: null,
      error: null,
      isUploading: false,
    }),
}));

export default useJobStore;
