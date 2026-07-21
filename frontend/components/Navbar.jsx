import { Link } from "react-router-dom";

function Navbar() {
    return (
        <div className="h-16 border-b border-slate-800 flex items-center justify-betweenpx-6">
            <Link to="/dashboard"><h2 className="text-xl font-semibold">Dashboard</h2></Link>
            <div className="flex items-center gap-4">
                <button className="bg-slate-800 px-4 py-2 rounded-lg">Notifications</button>
                <div className="w-10 h-10 rounded-full bg-blue-500 flex items-center justify-center text-white font-bold">R</div>
            </div>
        </div>
    );
}

export default Navbar;
