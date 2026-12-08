
import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  GoogleAuthProvider,
  signInWithPopup,
  signOut,
  onAuthStateChanged,
} from "firebase/auth";

import { auth } from "../firebase";

// =====================================
// EMAIL SIGN UP
// =====================================

export async function registerWithEmail(email, password) {
  const result = await createUserWithEmailAndPassword(
    auth,
    email,
    password
  );

  return result.user;
}

// =====================================
// EMAIL LOGIN
// =====================================

export async function loginWithEmail(email, password) {
  const result = await signInWithEmailAndPassword(
    auth,
    email,
    password
  );

  return result.user;
}

// =====================================
// GOOGLE LOGIN
// =====================================

const googleProvider = new GoogleAuthProvider();

export async function loginWithGoogle() {
  const result = await signInWithPopup(
    auth,
    googleProvider
  );

  return result.user;
}

// =====================================
// LOGOUT
// =====================================

export async function logoutUser() {
  await signOut(auth);
}

// =====================================
// AUTHENTICATION STATE
// =====================================

export function observeAuthState(callback) {
  return onAuthStateChanged(auth, callback);
}
