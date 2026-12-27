import { z } from "zod";

/** Shared server-side input validation for auth forms. */
export const registerSchema = z.object({
  name: z.string().trim().min(1, "Name is required").max(100),
  email: z.email("Enter a valid email address"),
  password: z.string().min(12, "Password must be at least 12 characters").max(128),
});

export const loginSchema = z.object({
  email: z.email("Enter a valid email address"),
  password: z.string().min(1, "Password is required").max(128),
});

export const forgotPasswordSchema = z.object({
  email: z.email("Enter a valid email address"),
});
