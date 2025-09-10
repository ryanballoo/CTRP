import React, { useState } from "react";

function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    // Simulate sending password reset email
    console.log("Password reset link sent to:", email);
    setSubmitted(true);
  };

  return (
    <div className="min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4">
      <div className="w-full max-w-md bg-[#1a1a1a] p-6 rounded-lg shadow-lg">
        <h1 className="text-2xl font-bold text-white text-center mb-6">
          Forgot Password
        </h1>

        {!submitted ? (
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Email Input */}
            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-[#111111] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            />

            {/* Submit Button */}
            <button
              type="submit"
              className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition"
            >
              Send Reset Link
            </button>
          </form>
        ) : (
          <div className="text-center text-green-400">
            <p>Password reset link has been sent to:</p>
            <p className="font-semibold">{email}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default ForgotPassword;
