import { BrowserRouter, Routes, Route } from "react-router-dom";

import Login from "./pages/Login";
import Catalogo from "./pages/Catalogo";
import PublicarNecesidad from "./pages/PublicarNecesidad";
import RegistrarHoras from "./pages/RegistrarHoras";
import Dashboard from "./pages/Dashboard";

function App() {
  return (
    <BrowserRouter>
      <Routes>

        <Route path="/" element={<Login />} />

        <Route path="/catalogo" element={<Catalogo />} />

        <Route path="/publicar" element={<PublicarNecesidad />} />

        <Route path="/horas" element={<RegistrarHoras />} />

        <Route path="/dashboard" element={<Dashboard />} />

      </Routes>
    </BrowserRouter>
  );
}

export default App;