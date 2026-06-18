import { useNavigate } from "react-router-dom";

function BotonVolver() {

    const navigate = useNavigate();

    return (

        <button onClick={() => navigate(-1)}>

            Volver

        </button>

    );

}

export default BotonVolver;