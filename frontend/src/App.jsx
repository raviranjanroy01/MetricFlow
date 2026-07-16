import { BrowserRouter, Routes, Route } from "react-router-dom";

import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import StatCard from "./components/StatCard";

import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import Reports from "./pages/Reports";
import Profile from "./pages/Profile";


function App() {
  return (
    <BrowserRouter>

      <div className="flex min-h-screen bg-slate-950 text-white">

        <Sidebar />

        <div className="flex-1">

          <Navbar />

          <div className="p-8">

            <h1 className="text-4xl font-bold mb-2">
              Dashboard
            </h1>

            <p className="text-slate-400">
              data processing overview
            </p>
            <div className="grid grid-cols-4 gap-6">

              <StatCard
                title="Total Files"
                value="124"
              />

              <StatCard
                title="Success"
                value="98%"
              />

              <StatCard
                title="Failed"
                value="2%"
              />

              <StatCard
                title="Warnings"
                value="12"
              />
              </div>

          </div>

        </div>

      </div>

    </BrowserRouter>
  );
} 
    
    export default App;