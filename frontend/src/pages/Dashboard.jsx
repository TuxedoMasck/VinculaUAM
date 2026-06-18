import { useEffect, useState } from "react";
import BotonVolver from "../components/BotonVolver";
import BotonInicio from "../components/BotonInicio";

function Dashboard() {
    const [proyectos, setProyectos] = useState([]);
    const [postulaciones, setPostulaciones] = useState([]);

    // Función centralizada para cargar toda la información
    function cargarDatos() {
        // Cargar Proyectos
        fetch("http://192.168.100.38:8000/proyectos")
            .then((res) => res.json())
            .then((datos) => setProyectos(datos))
            .catch((err) => console.error("Error proyectos:", err));

        // Cargar Postulaciones
        fetch("http://192.168.100.38:8000/postulaciones")
            .then((res) => res.json())
            .then((datos) => setPostulaciones(datos))
            .catch((err) => console.error("Error postulaciones:", err));
    }

    // Se ejecuta al cargar la pantalla por primera vez
    useEffect(() => {
        cargarDatos();
    }, []);

    // Función para que la coordinadora apruebe o rechace
    function cambiarEstado(id, nuevoEstado) {
        fetch(`http://192.168.100.38:8000/postulaciones/${id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ estado: nuevoEstado })
        })
            .then((respuesta) => {
                if (!respuesta.ok) throw new Error("Error en el servidor");
                alert(`La postulación fue marcada como: ${nuevoEstado}`);
                cargarDatos(); // Recargamos las tablas para que el cambio se vea inmediato
            })
            .catch((error) => alert("Hubo un error al actualizar el estado."));
    }

    return (
        <div>
            <h1>VínculaUAM</h1>
            <h2>Panel de Coordinación</h2>
            <p>Control y seguimiento de proyectos y postulaciones.</p>

            {/* TABLA 1: POSTULACIONES (GESTIÓN) */}
            <h3>Solicitudes Pendientes</h3>
            <table border="1" cellPadding="10" style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse', marginBottom: '30px' }}>
                <thead style={{ backgroundColor: '#4b0082', color: 'white' }}>
                    <tr>
                        <th>Estudiante</th>
                        <th>Proyecto solicitado</th>
                        <th>Estado</th>
                        <th>Acción</th>
                    </tr>
                </thead>
                <tbody>
                    {postulaciones.length === 0 ? (
                        <tr>
                            <td colSpan="4" style={{ textAlign: "center" }}>No hay postulaciones nuevas.</td>
                        </tr>
                    ) : (
                        postulaciones.map((post) => (
                            <tr key={post.id}>
                                <td>{post.estudiante}</td>
                                <td>{post.proyecto}</td>
                                <td style={{ fontWeight: 'bold' }}>{post.estado.toUpperCase()}</td>
                                <td>
                                    {post.estado === "pendiente" && (
                                        <>
                                            <button
                                                onClick={() => cambiarEstado(post.id, "aprobado")}
                                                style={{ backgroundColor: 'green', color: 'white', marginRight: '5px' }}>
                                                Aprobar
                                            </button>
                                            <button
                                                onClick={() => cambiarEstado(post.id, "rechazado")}
                                                style={{ backgroundColor: 'red', color: 'white' }}>
                                                Rechazar
                                            </button>
                                        </>
                                    )}
                                </td>
                            </tr>
                        ))
                    )}
                </tbody>
            </table>

            {/* TABLA 2: PROYECTOS GENERALES */}
            <h3>Proyectos Activos en el Sistema</h3>
            <table border="1" cellPadding="10" style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
                <thead style={{ backgroundColor: '#20232a', color: '#61dafb' }}>
                    <tr>
                        <th>Folio</th>
                        <th>Título</th>
                        <th>Horas</th>
                        <th>Estado Actual</th>
                    </tr>
                </thead>
                <tbody>
                    {proyectos.length === 0 ? (
                        <tr>
                            <td colSpan="4" style={{ textAlign: "center" }}>No hay proyectos registrados.</td>
                        </tr>
                    ) : (
                        proyectos.map((proyecto) => (
                            <tr key={proyecto.id}>
                                <td>#{proyecto.id}</td>
                                <td>{proyecto.titulo}</td>
                                <td>{proyecto.horas} hrs</td>
                                <td>{proyecto.estado}</td>
                            </tr>
                        ))
                    )}
                </tbody>
            </table>

            <br /><br />
            <BotonVolver />
            <br /><br />
            <BotonInicio />
        </div>
    );
}

export default Dashboard;