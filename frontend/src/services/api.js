import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for debugging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    
    // Handle common errors
    if (error.response?.status === 401) {
      console.log('Unauthorized request');
    } else if (error.response?.status === 500) {
      console.log('Server error');
    }
    
    return Promise.reject(error);
  }
);

// API endpoints
export const fetchFeed = async (params = {}) => {
  try {
    const queryParams = new URLSearchParams();
    
    if (params.skip !== undefined) queryParams.append('skip', params.skip);
    if (params.limit !== undefined) queryParams.append('limit', params.limit);
    if (params.category) queryParams.append('category', params.category);
    
    const url = `/feed${queryParams.toString() ? '?' + queryParams.toString() : ''}`;
    const response = await api.get(url);
    return response;
  } catch (error) {
    console.error('Error fetching feed:', error);
    throw error;
  }
};

export const startWorkingOnIt = async (data) => {
  try {
    const response = await api.post('/start-working', data);
    return response;
  } catch (error) {
    console.error('Error starting work:', error);
    throw error;
  }
};

export const recordInteraction = async (data) => {
  try {
    const response = await api.post('/interaction', data);
    return response;
  } catch (error) {
    console.error('Error recording interaction:', error);
    throw error;
  }
};

export const getStats = async () => {
  try {
    const response = await api.get('/stats');
    return response;
  } catch (error) {
    console.error('Error fetching stats:', error);
    throw error;
  }
};

export const getCategories = async () => {
  try {
    const response = await api.get('/categories');
    return response;
  } catch (error) {
    console.error('Error fetching categories:', error);
    throw error;
  }
};

export const triggerScrape = async () => {
  try {
    const response = await api.post('/scrape');
    return response;
  } catch (error) {
    console.error('Error triggering scrape:', error);
    throw error;
  }
};

export const healthCheck = async () => {
  try {
    const response = await api.get('/');
    return response;
  } catch (error) {
    console.error('Error checking health:', error);
    throw error;
  }
};

export default api;
