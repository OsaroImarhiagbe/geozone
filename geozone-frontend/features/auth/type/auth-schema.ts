import { z } from "zod"; // zod v4

export const PASSWORD_MIN_LENGTH = 12;
export const PASSWORD_MAX_LENGTH = 128;

// Trims, validates, then lowercases, so `parsed.data.email` is ready to send.
// Empty input fails at min(1) only; pipe() stops before the format check.
const emailField = z
  .string()
  .trim()
  .min(1, "Enter your email address.")
  .max(254, "Enter a valid email address.")
  .pipe(z.email("Enter a valid email address."))
  .transform((v) => v.toLowerCase());

// Login checks shape only, not strength. Password policy belongs on signup;
// enforcing it here leaks your rules and locks out older accounts.
export const loginSchema = z.object({
  email: emailField,
  password: z
    .string()
    .min(1, "Enter your password.")
    .max(PASSWORD_MAX_LENGTH, "Password is too long."),
});

// Length-based policy per NIST SP 800-63B: no composition rules. Breached and
// common-password checks must live on the server; the server re-validates all.
export const signupSchema = z
  .object({
    firstName: z.string(),
    lastName: z.string(),
    email: emailField,
    password: z
      .string()
      .min(1, "Create a password.")
      .min(
        PASSWORD_MIN_LENGTH,
        `Use at least ${PASSWORD_MIN_LENGTH} characters.`,
      )
      .max(
        PASSWORD_MAX_LENGTH,
        `Use ${PASSWORD_MAX_LENGTH} characters or fewer.`,
      ),
    confirmPassword: z.string().min(1, "Re-enter your password."),
  })
  .refine((d) => d.password === d.confirmPassword, {
    message: "Passwords don't match.",
    path: ["confirmPassword"],
  });

// Form state is raw strings; parsed output is the normalized payload.
export type LoginFields = z.input<typeof loginSchema>;
export type LoginPayload = z.output<typeof loginSchema>;
export type SignupFields = z.input<typeof signupSchema>;
export type SignupPayload = z.output<typeof signupSchema>;

export type LoginErrors = Partial<Record<keyof LoginFields, string>>;
export type SignupErrors = Partial<Record<keyof SignupFields, string>>;

// Collapses zod issues to one message per field (the first one wins).
export function getFieldErrors<T extends string>(
  error: z.ZodError,
): Partial<Record<T, string>> {
  const out: Partial<Record<T, string>> = {};
  for (const issue of error.issues) {
    const key = issue.path[0];
    if (typeof key === "string" && !(key in out)) {
      out[key as T] = issue.message;
    }
  }
  return out;
}
