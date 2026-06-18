import { useNavigate } from "react-router-dom";

function BotonInicio() {

    const navigate = useNavigate();

    return (

        <button onClick={() => navigate("/")}>

            Inicio

        </button>

    );

}

export default BotonInicio;