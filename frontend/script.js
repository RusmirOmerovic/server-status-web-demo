// Access HTML elements through their IDs
const button = document.getElementById("load-servers");
const output = document.getElementById("output");
const tableBody = document.getElementById("server-table-body");
const addServerForm = document.getElementById("add-server-form");

// FUNCTIONS

// Send an HTTP POST request to the backend and add a new server
async function addServer(serverData) {
  const url = "/servers";
  const options = {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(serverData),
  };
  try {
    const response = await fetch(url, options);
    if (!response.ok) {
      throw new Error(`ERROR! Response status: ${response.status}`);
    }

    const result = await response.json();
    console.log(result);
  } catch (error) {
    console.error(error.message);
  }
}

// LOADING SERVERS EVENTLISTENER

button.addEventListener("click", async function () {
  try {
    // Send an HTTP GET request to the backend
    const response = await fetch("/servers");

    // Check whether the HTTP request was successful
    if (!response.ok) {
      throw new Error("Failed to load servers.");
    }

    // Parse the JSON response into a JavaScript object
    const servers = await response.json();

    // Log server information for debugging
    for (const [name, server] of Object.entries(servers)) {
      console.log(name, server);
    }

    // Clear existing table rows to prevent duplicates
    tableBody.textContent = "";

    // Create a table row for each server
    for (const [name, server] of Object.entries(servers)) {
      const row = document.createElement("tr");

      // Create a table cell for each server attribute and name
      for (const value of [
        name,
        server.status,
        server.ip,
        server.os,
        server.role,
      ]) {
        const cell = document.createElement("td");

        // Replace missing values with a placeholder
        cell.textContent = value ?? "-";
        row.appendChild(cell);
      }

      // Insert the completed row into the table
      tableBody.appendChild(row);
    }

    // Display formatted JSON for debugging
    output.textContent = JSON.stringify(servers, null, 2);
  } catch (error) {
    console.error("Error loading servers:", error);
    output.textContent = "Error loading servers: " + error.message;
  }
});

// ADDING SERVER SUBMIT
addServerForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  console.log("Form submitted!");

  // Get form data
  const serverName = document.getElementById("server-name").value;
  const serverIp = document.getElementById("server-ip").value;
  const serverOs = document.getElementById("server-os").value;
  const serverRole = document.getElementById("server-role").value;

  // Log form values for debugging
  console.log("Server Name:", serverName);
  console.log("Server IP:", serverIp);
  console.log("Server OS:", serverOs);
  console.log("Server Role:", serverRole);

  // Prepare request data for the backend

  const serverData = {
    server_name: serverName,
    ip: serverIp,
    os: serverOs,
    role: serverRole,
  };

  // Show the object in the console for debugging
  console.log(serverData);
  await addServer(serverData);
});
