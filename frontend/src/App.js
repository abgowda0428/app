import React, { useState } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Text2SQL from "./pages/Text2SQL";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Text2SQL />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;