import Head from "next/head";

const HomePage = () => {
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

  return (
    <>
      <Head>
        <title>Zakovat Tournaments Platform</title>
      </Head>
      <main className="container">
        <h1>Welcome to Zakovat</h1>
        <p>
          This is the starter interface for the Zakovat Tournaments Platform. The
          API is served from <code>{apiBaseUrl}</code>.
        </p>
      </main>
    </>
  );
};

export default HomePage;
