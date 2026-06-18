import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";

import BotonVolver from "../components/BotonVolver";
import BotonInicio from "../components/BotonInicio";

function Catalogo() {
    const navigate = useNavigate();
    const [proyectos, setProyectos] = useState([]);

    useEffect(() => {
        fetch("http://192.168.100.38:8000/proyectos")
            .then((respuesta) => respuesta.json())
            .then((datos) => {
                setProyectos(datos);
            });
    }, []);

    // --- FUNCIÓN PARA ENVIAR LA POSTULACIÓN CON IDENTIDAD ---
    function postularse(idProyecto) {
        // 1. Recuperamos al usuario de la memoria
        const usuarioGuardado = localStorage.getItem("usuario");

        if (!usuarioGuardado) {
            alert("Error: No has iniciado sesión.");
            navigate("/");
            return;
        }

        // Convertimos el texto guardado de vuelta a un objeto de JavaScript
        const usuario = JSON.parse(usuarioGuardado);

        // 2. Enviamos ambos IDs reales a FastAPI
        fetch("http://192.168.100.38:8000/postulaciones", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                proyecto_id: idProyecto,
                estudiante_id: usuario.id // ¡Aquí inyectamos el ID de Karen!
            })
        })
            .then((respuesta) => {
                if (!respuesta.ok) {
                    throw new Error("El servidor rechazó los datos");
                }
                return respuesta.json();
            })
            .then((datos) => {
                alert("¡Postulación enviada con éxito! Tu estado actual es: Pendiente.");
            })
            .catch((error) => {
                console.error("Error al postularse:", error);
                alert("Hubo un error de conexión al intentar postularte.");
            });
    }

    return (
        <div>
            <h1>VínculaUAM</h1>
            <h2>Catálogo de proyectos</h2>
            <p>Selecciona un proyecto y postúlate.</p>

            {proyectos.map((proyecto) => (
                <div key={proyecto.id}>
                    <h3>{proyecto.titulo}</h3>
                    <p>{proyecto.horas} horas</p>
                    <p>Estado: {proyecto.estado}</p>

                    <button onClick={() => postularse(proyecto.id)}>
                        Postularme
                    </button>
                    <hr />
                </div>
            ))}

            <BotonVolver />
            <br /><br />
            <BotonInicio />
        </div>
    );
}

export default Catalogo;