import React from "react";
import {
  PieChart, Pie, Cell,
  BarChart, Bar, XAxis, YAxis, Tooltip,
  LineChart, Line, CartesianGrid
} from "recharts";

const COLORS = ["#2563EB", "#F97316", "#22C55E"];

// Dummy data
const pieData = [
  { name: "Completed", value: 60 },
  { name: "In Progress", value: 25 },
  { name: "Not Started", value: 15 },
];

const barData = [
  { name: "Week 1", completed: 4, pending: 2 },
  { name: "Week 2", completed: 6, pending: 1 },
  { name: "Week 3", completed: 5, pending: 3 },
  { name: "Week 4", completed: 7, pending: 1 },
];

const lineData = [
  { name: "Mon", activity: 20 },
  { name: "Tue", activity: 35 },
  { name: "Wed", activity: 40 },
  { name: "Thu", activity: 30 },
  { name: "Fri", activity: 50 },
];

function DashboardCharts() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {/* Pie Chart */}
      <div className="bg-[#1a1a1a] p-4 rounded-lg shadow-lg">
        <h3 className="text-white mb-2 text-center">Completion Rate</h3>
        <PieChart width={200} height={200}>
          <Pie
            data={pieData}
            cx={100}
            cy={100}
            labelLine={false}
            outerRadius={80}
            dataKey="value"
          >
            {pieData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index]} />
            ))}
          </Pie>
        </PieChart>
      </div>

      {/* Bar Chart */}
      <div className="bg-[#1a1a1a] p-4 rounded-lg shadow-lg">
        <h3 className="text-white mb-2 text-center">Modules Completed</h3>
        <BarChart width={300} height={200} data={barData}>
          <XAxis dataKey="name" stroke="#fff" />
          <YAxis stroke="#fff" />
          <Tooltip />
          <Bar dataKey="completed" fill="#2563EB" />
          <Bar dataKey="pending" fill="#F97316" />
        </BarChart>
      </div>

      {/* Line Chart */}
      <div className="bg-[#1a1a1a] p-4 rounded-lg shadow-lg">
        <h3 className="text-white mb-2 text-center">Weekly Activity</h3>
        <LineChart width={300} height={200} data={lineData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" stroke="#fff" />
          <YAxis stroke="#fff" />
          <Tooltip />
          <Line type="monotone" dataKey="activity" stroke="#22C55E" />
        </LineChart>
      </div>
    </div>
  );
}

export default DashboardCharts;
