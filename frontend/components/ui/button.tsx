import * as React from "react";

import { cn } from "@/lib/utils";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger" | "outline";
  size?: "sm" | "md" | "icon";
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", type = "button", ...props }, ref) => {
    const variants: Record<string, string> = {
      primary: "bg-[#2563EB] text-white hover:bg-[#1D4ED8] focus-visible:ring-[#2563EB]",
      secondary: "bg-[#F8FAFC] text-[#111827] hover:bg-[#F1F5F9] border border-[#E5E7EB]",
      outline: "border border-[#E5E7EB] bg-white text-[#111827] hover:bg-[#F8FAFC]",
      ghost: "bg-transparent text-[#64748B] hover:bg-[#F8FAFC] hover:text-[#111827]",
      danger: "bg-red-600 text-white hover:bg-red-700 focus-visible:ring-red-600",
    };
    const sizes: Record<string, string> = {
      sm: "h-8 px-3 text-xs rounded-md",
      md: "h-9 px-4 text-sm rounded-lg",
      icon: "h-8 w-8 rounded-lg flex items-center justify-center",
    };
    return (
      <button
        ref={ref}
        type={type}
        className={cn(
          "inline-flex items-center justify-center gap-2 font-medium transition-colors " +
            "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-1 " +
            "disabled:opacity-50 disabled:pointer-events-none",
          variants[variant],
          sizes[size],
          className
        )}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";
