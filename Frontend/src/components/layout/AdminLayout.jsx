import React from "react";
import AdminHeader from "../admin/header/AdminHeader";

function AdminLayout({ children }) {
  return (
    <div className="min-h-screen bg-[#0a0f1c]">
      {/* Admin Header */}
      <AdminHeader />
      
      {/* Main Content Area */}
      <main className="p-6">
        {children}
      </main>
    </div>
  );
}

export default AdminLayout;