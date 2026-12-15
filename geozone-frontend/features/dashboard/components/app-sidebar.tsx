"use client";

import * as React from "react";
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  House,
  Map,
  Orbit,
  BookOpen,
  FileText,
  Headset,
  Award,
  Rocket,
  Sparkles,
} from "lucide-react";

import { useAuthStore } from "@/features/auth/store/useAuthStore";
import { useRouter } from "next/navigation";
import { NavUser } from "@/components/nav-user";

const discoverItems = [
  { title: "Home", icon: House, url: "/dashboard", active: true },
  { title: "Explore Map", icon: Map, url: "/map" },
  { title: "Zoning & Codes", icon: BookOpen, url: "/zoning" },
  { title: "Permits", icon: FileText, url: "/permits" },
  { title: "311 Services", icon: Headset, url: "/services" },
  { title: "Licenses", icon: Award, url: "/licenses" },
  { title: "AI Assistant", icon: Sparkles, url: "/ai" },
];

const data = {
  user: {
    name: "shadcn",
    email: "m@example.com",
    avatar: "/avatars/shadcn.jpg",
  },
};

export function AppSidebar({ ...props }: React.ComponentProps<typeof Sidebar>) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  const router = useRouter();

  return (
    <Sidebar {...props} className="border-r border-white/10 bg-[#070C14]">
      {/* Header */}
      <SidebarHeader className="border-b border-white/10 bg-[#070C14] p-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-md border border-cyan-400/40 bg-cyan-400/10">
            <Orbit className="h-4 w-4 text-cyan-300" />
          </div>

          <span className="font-mono text-xl font-bold tracking-tight text-slate-50">
            Civicly AI
          </span>
        </div>
      </SidebarHeader>

      {/* Navigation */}
      <SidebarContent className="flex flex-col bg-[#070C14] p-2">
        <SidebarGroup>
          <SidebarGroupContent>
            <SidebarMenu>
              {discoverItems.map((item) => {
                const IconComponent = item.icon;

                return (
                  <SidebarMenuItem key={item.title}>
                    <SidebarMenuButton
                      render={<a href={item.url} />}
                      className={`relative font-mono text-sm font-medium transition-colors hover:bg-white/5 hover:text-slate-100 ${
                        item.active
                          ? "bg-cyan-400/10 text-cyan-300 before:absolute before:inset-y-1.5 before:left-0 before:w-0.5 before:rounded-full before:bg-cyan-400"
                          : "text-slate-500"
                      }`}
                    >
                      <IconComponent />
                      {item.title}
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                );
              })}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>

        {/* Authentication CTA */}
        {!isAuthenticated && (
          <Card className="mt-auto mx-1 mb-2 shrink-0 border-white/10 bg-[#172438] text-center shadow-none">
            <CardHeader className="items-center space-y-3 pb-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-cyan-400/10">
                <Rocket className="h-5 w-5 text-cyan-400" />
              </div>

              <CardTitle className="font-sans text-sm font-semibold text-white">
                Get the full Civicly experience
              </CardTitle>

              <CardDescription className="font-sans text-sm leading-relaxed text-slate-400">
                Create an account to save searches, track applications, and
                organize properties.
              </CardDescription>
            </CardHeader>

            <CardContent className="space-y-3 pt-0">
              <Button
                onClick={() => router.push("/signup")}
                className="h-10 w-full cursor-pointer bg-emerald-400 text-sm font-semibold text-slate-950 hover:bg-emerald-300"
              >
                Sign Up
              </Button>

              <Button
                onClick={() => router.push("/login")}
                className="h-10 w-full cursor-pointer bg-emerald-400 text-sm font-semibold text-slate-950 hover:bg-emerald-300"
              >
                Login
              </Button>
            </CardContent>
          </Card>
        )}
      </SidebarContent>

      {/* Footer */}
      {isAuthenticated && (
        <SidebarFooter className="border-t border-white/10 bg-[#070C14] p-3">
          <NavUser user={data.user} />
        </SidebarFooter>
      )}
    </Sidebar>
  );
}
