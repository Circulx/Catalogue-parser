import axios from 'axios';
import { Product, ChatReference } from '../types/product';

const API = axios.create({
  baseURL: '/api' 
});

export const uploadCatalogue = async (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await API.post<{products: Product[]}>('/upload-catalogue', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return response.data;
};

export const getProducts = async () => {
  const response = await API.get<Product[]>('/products');
  return response.data;
};

export const sendChatMessage = async (chatReq: ChatReference) => {
  const response = await API.post<{response: string, product_update?: Product}>('/chat', chatReq);
  return response.data;
};

export const generateImage = async (productId: number) => {
    const response = await API.post<Product>(`/generate-image/${productId}`);
    return response.data;
}
