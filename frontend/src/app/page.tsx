import Link from "next/link";

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50">
      <h1 className="mb-4 text-5xl font-extrabold text-gray-900">AI Email Copilot</h1>
      <p className="mb-8 text-xl text-gray-600">Your smart assistant for managing and writing emails.</p>
      <Link href="/login" className="px-6 py-3 text-lg font-medium text-white bg-blue-600 rounded-full hover:bg-blue-700">
        Get Started
      </Link>
    </div>
  );
}
