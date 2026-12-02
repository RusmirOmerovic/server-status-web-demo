const button = document.getElementById("load-servers");
const output = document.getElementById("output");
const tableBody = document.getElementById("server-table-body");

button.addEventListener("click", async function () {
    const response = await fetch("/servers");
    const servers = await response.json();
    for (const [name, server] of Object.entries(servers)) {
    console.log(name, server);
    }

    tableBody.textContent = "";

    for (const [name, server] of Object.entries(servers)) {
        const row = document.createElement("tr");

        for (const value of [name, server.status, server.ip, server.os, server.role]) {
            const cell = document.createElement("td");
            cell.textContent = value ?? "-";
            row.appendChild(cell);
        }

        tableBody.appendChild(row);
    }


    output.textContent = JSON.stringify(servers, null, 2);
});