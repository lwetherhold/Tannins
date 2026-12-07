import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import Home from "./pages/Home.jsx";
import Scan from "./pages/Scan.jsx";
import Guides from "./pages/Guides.jsx";
import SpeciesDetail from "./pages/SpeciesDetail.jsx";
import Microfauna from "./pages/Microfauna.jsx";
import Lab from "./pages/Lab.jsx";
import About from "./pages/About.jsx";
import CheckIn from "./pages/CheckIn.jsx";
import Label from "./pages/Label.jsx";
import Submit from "./pages/Submit.jsx";
import NotFound from "./pages/NotFound.jsx";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/scan" element={<Scan />} />
        <Route path="/guides" element={<Guides />} />
        <Route path="/guides/:slug" element={<SpeciesDetail />} />
        <Route path="/microfauna" element={<Microfauna />} />
        <Route path="/lab" element={<Lab />} />
        <Route path="/about" element={<About />} />
        <Route path="/checkin" element={<CheckIn />} />
        <Route path="/label" element={<Label />} />
        <Route path="/submit" element={<Submit />} />
        <Route path="/identify" element={<Navigate to="/scan" replace />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
