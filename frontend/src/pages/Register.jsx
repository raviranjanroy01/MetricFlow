import { useState } from "react";

function Register() {
    const [email, setEmail] = useState("");
    const[password, setPassword] = useState("");

    const handleRegister = async () => {
    const response = await fetch(
      "http://127.0.0.1:8000/register",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          email,
          password
        })
      }
    );
    const data = await response.json();

    console.log(data);

    alert("User Registered");
};

return (
    <div>
        <h1>Register</h1>
        <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
        />

        <br />
        <br />
        
        <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
        />
        
    <br />
    <br />

    <button onClick={handleRegister}>
       Register
    </button>
    
    </div>
);
}
export default Register;