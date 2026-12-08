import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyCgB7fnnYlStuykOGbgE_vgo4ZnUDgeF7Y",
  authDomain: "nexus-ai-production-c8d24.firebaseapp.com",
  projectId: "nexus-ai-production-c8d24",
  storageBucket: "nexus-ai-production-c8d24.firebasestorage.app",
  messagingSenderId: "681130872462",
  appId: "1:681130872462:web:6dcaf2d643fffbfba243df",
};

const app = initializeApp(firebaseConfig);

export const auth = getAuth(app);
