import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000", // backend base
});

export async function generatePortfolio(file,user_prompt) {
  const form = new FormData();
  form.append("resume", file);
  form.append("theme", user_prompt);
  
  const { data } = await api.post(`/ai/complete-generate-portfolio`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  // console.log(data);
  return data; 
}

export default api;
