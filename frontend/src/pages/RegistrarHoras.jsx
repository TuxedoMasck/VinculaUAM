import { useState } from "react";
import { useNavigate } from "react-router-dom";

import BotonVolver from "../components/BotonVolver";
import BotonInicio from "../components/BotonInicio";


function RegistrarHoras() {

    const navigate = useNavigate();

    const [horas, setHoras] = useState("");
    const [descripcion, setDescripcion] = useState("");

    function guardarHoras() {

        if (!horas || !descripcion) {

            alert("Completa todos los campos.");

            return;

        }

        alert("Horas registradas correctamente.");

        navigate("/");

    }

    return (

        <div>
            <h1>VínculaUAM</h1>

            <h2>Registrar horas</h2>

            <p>
                Registra las horas realizadas en tu proyecto.
            </p>

            <h2>220 / 480 horas</h2>

            <input
                type="number"
                placeholder="Horas realizadas"
                value={horas}
                onChange={(e) => setHoras(e.target.value)}
            />

            <br /><br />

            <textarea
                placeholder="Descripción de la actividad"
                value={descripcion}
                onChange={(e) => setDescripcion(e.target.value)}
            />

            <br /><br />

            <button onClick={guardarHoras}>

                Guardar

            </button>

            <br /><br />

            <BotonVolver />

            <br /><br />

            <BotonInicio />
        </div>

    );

}

export default RegistrarHoras;