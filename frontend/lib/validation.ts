import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

export const registerSchema = loginSchema.extend({
  full_name: z.string().min(2, "Full name is required").max(200),
  password: z.string().min(8, "Password must be at least 8 characters"),
});

export const uploadDocumentSchema = z.object({
  name: z.string().min(2, "Document name is required").max(255),
  category: z.enum(["HEALTH", "MOTOR", "LIFE", "TRAVEL", "GENERAL"]),
  document_type: z.enum([
    "POLICY",
    "FAQ",
    "CLAIM_GUIDE",
    "EXCLUSIONS",
    "TERMS_AND_CONDITIONS",
    "GENERAL_KNOWLEDGE",
  ]),
  version: z.string().min(1, "Version is required").max(64),
  effective_from: z.string().optional(),
  effective_to: z.string().optional(),
});

export function validatePdfFile(file: File | null, maxMb = 25): string | null {
  if (!file) return "Please select a PDF file";
  if (!file.name.toLowerCase().endsWith(".pdf")) return "Only PDF files (.pdf) are allowed";
  if (file.type && file.type !== "application/pdf") return "File must be a valid PDF";
  if (file.size === 0) return "File is empty";
  if (file.size > maxMb * 1024 * 1024) return `File exceeds ${maxMb} MB limit`;
  return null;
}
