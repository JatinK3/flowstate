import axios from 'axios';

const API_URL = 'http://localhost:8000';

export const getTasks = async () => {
  const response = await axios.get(`${API_URL}/tasks`);
  return response.data;
};

export const createTask = async (task) => {
  const response = await axios.post(`${API_URL}/create`, task);
  return response.data;
};

export const updateTask = async (id, task) => {
  const response = await axios.put(`${API_URL}/update/${id}`, task);
  return response.data;
};

export const deleteTask = async (id) => {
  const response = await axios.delete(`${API_URL}/delete/${id}`);
  return response.data;
};

export const activateTask = async (id) => {
  const response = await axios.post(`${API_URL}/task/${id}/activate`);
  return response.data;
};

export const completeTask = async (id) => {
  const response = await axios.post(`${API_URL}/task/${id}/complete`);
  return response.data;
};

export const archiveTask = async (id) => {
  const response = await axios.post(`${API_URL}/task/${id}/archive`);
  return response.data;
};
