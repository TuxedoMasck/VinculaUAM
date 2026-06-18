import { useState } from "react";
import { useNavigate } from "react-router-dom";

import BotonVolver from "../components/BotonVolver";
import BotonInicio from "../components/BotonInicio";

function PublicarNecesidad() {
    const navigate = useNavigate();

    const [titulo, setTitulo] = useState("");
    const [descripcion, setDescripcion] = useState("");

    function publicar() {
        if (!titulo || !descripcion) {
            alert("Completa todos los campos.");
            return;
        }

        // 1. Recuperamos la identidad del usuario desde la memoria
        const usuarioGuardado = localStorage.getItem("usuario");

        if (!usuarioGuardado) {
            alert("Error: No has iniciado sesión.");
            navigate("/");
            return;
        }

        const usuario = JSON.parse(usuarioGuardado);

        // 2. Empaquetamos los datos incluyendo el ID real del líder
        const nuevoProyecto = {
            titulo: titulo,
            descripcion: descripcion,
            horas: 120,
            lider_id: usuario.id // ¡Aquí inyectamos el ID!
        };

        // 3. Enviamos los datos al backend
        fetch("http://192.168.100.38:8000/proyectos", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(nuevoProyecto)
        })
            .then((respuesta) => {
                if (!respuesta.ok) {
                    throw new Error("El servidor rechazó los datos");
                }
                return respuesta.json();
            })
            .then((datos) => {
                alert("Solicitud enviada correctamente.");
                navigate("/catalogo");
            })
            .catch((error) => {
                console.error("Error real al guardar:", error);
                alert("Error al guardar en la base de datos.");
            });
    }

    return (
        <div>
            <h1>VínculaUAM</h1>
            <h2>Publicar una necesidad</h2>
            <p>Describe la necesidad de tu comunidad.</p>

            <input
                type="text"
                placeholder="Título"
                value={titulo}
                onChange={(e) => setTitulo(e.target.value)}
            />
            <br /><br />

            <textarea
                placeholder="Describe la necesidad"
                value={descripcion}
                onChange={(e) => setDescripcion(e.target.value)}
            />
            <br /><br />

            <button onClick={publicar}>
                Enviar
            </button>
            <br /><br />

            <BotonVolver />
            <br /><br />
            <BotonInicio />
        </div>
    );
}

export default PublicarNecesidad;