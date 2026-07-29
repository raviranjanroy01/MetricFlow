import {
  LayoutDashboard,
  Upload,
  FileText,
  User
} from "lucide-react";

function Sidebar() {
  return (
    <div className="w-64 h-screen bg-slate-900 border-r border-slate-800 p-6">

      <h1 className="text-3xl font-bold text-blue-500 mb-12">
        MetricFlow
      </h1>

      <div className="space-y-3">

        <button className="flex items-center gap-3 w-full p-3 rounded-xl hover:bg-slate-800 transition">
          <LayoutDashboard size={20} />
          Dashboard
        </button>

        <button className="flex items-center gap-3 w-full p-3 rounded-xl hover:bg-slate-800 transition">
          <Upload size={20} />
          Upload
        </button>

        <button className="flex items-center gap-3 w-full p-3 rounded-xl hover:bg-slate-800 transition">
          <FileText size={20} />
          Reports
        </button>

        <button className="flex items-center gap-3 w-full p-3 rounded-xl hover:bg-slate-800 transition">
          <User size={20} />
          Profile
        </button>

      </div>

    </div>
  );
}

export default Sidebar;