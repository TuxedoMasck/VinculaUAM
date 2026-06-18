import { useState } from "react";
import { useNavigate } from "react-router-dom";

function Login() {
    const navigate = useNavigate();
    const [email, setEmail] = useState("");

    function hacerLogin(correoAUsar) {
        if (!correoAUsar) {
            alert("Por favor ingresa un correo.");
            return;
        }

        fetch("http://192.168.100.38:8000/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: correoAUsar })
        })
            .then(respuesta => {
                if (!respuesta.ok) throw new Error("Usuario no encontrado");
                return respuesta.json();
            })
            .then(usuario => {
                // Guardamos todos los datos del usuario en la memoria del navegador
                localStorage.setItem("usuario", JSON.stringify(usuario));
                alert(`¡Bienvenido/a, ${usuario.nombre}!`);

                // El sistema decide a qué pantalla mandarte según tu rol
                if (usuario.rol === "estudiante") {
                    navigate("/catalogo");
                } else if (usuario.rol === "lider_comunitario") {
                    navigate("/publicar");
                } else if (usuario.rol === "coordinacion") {
                    navigate("/dashboard");
                }
            })
            .catch(error => {
                alert("Error: Correo no registrado en el sistema.");
            });
    }

    return (
        <div>
            <h1>VínculaUAM</h1>
            <h2>Conectando estudiantes y comunidades</h2>

            <p>Ingresa tu correo institucional o comunitario:</p>
            <input
                type="email"
                placeholder="ejemplo@uam.mx"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
            />
            <button onClick={() => hacerLogin(email)}>Ingresar</button>

            <br /><br /><hr /><br />

            <p><strong>Accesos rápidos (Pruebas)</strong></p>
            <button onClick={() => hacerLogin("karen@uam.mx")}>
                Entrar como Estudiante (Karen)
            </button>
            <br /><br />
            <button onClick={() => hacerLogin("miguel@comunidad.mx")}>
                Entrar como Líder (Don Miguel)
            </button>
            <br /><br />
            <button onClick={() => hacerLogin("claudia@uam.mx")}>
                Entrar como Coordinadora (Lic. Claudia)
            </button>
        </div>
    );
}

export default Login;