// Alert function
function showAlert(message, type) {
  const alertDiv = document.createElement("div");
  alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
  alertDiv.innerHTML = `
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            `;
  document.getElementById("alertContainer").appendChild(alertDiv);

  setTimeout(() => {
    alertDiv.remove();
  }, 4000);
}

// Search functionality
document.getElementById("searchInput").addEventListener("keyup", function () {
  const filter = this.value.toLowerCase();
  const rows = document.querySelectorAll("#employeeTableBody tr");
  let visibleCount = 0;

  rows.forEach((row) => {
    const cells = row.cells;
    const empId = cells[0].textContent.toLowerCase();
    const name = cells[1].textContent.toLowerCase();

    // Match if Emp ID contains filter OR Name starts with filter
    if (empId.includes(filter) || name.startsWith(filter)) {
      row.style.display = "";
      visibleCount++;
    } else {
      row.style.display = "none";
    }
  });

  // Show/hide "no record found" message
  const noRecordDiv = document.getElementById("noRecordFound");
  const tableDiv = document.querySelector(".table-responsive");

  if (visibleCount === 0 && filter !== "") {
    noRecordDiv.style.display = "block";
    tableDiv.style.display = "none";
  } else {
    noRecordDiv.style.display = "none";
    tableDiv.style.display = "block";
  }
});

// Auto Genrate Employeee ID
document
  .getElementById("addEmployeeModal")
  .addEventListener("show.bs.modal", async () => {
    const response = await fetch("/generate_emp_id");
    const data = await response.json();
    document.getElementById("addEmpId").value = data.emp_id;
  });

// Add employee
function addEmployee() {
  const empId = document.getElementById("addEmpId").value;
  const name = document.getElementById("addName").value;
  const email = document.getElementById("addEmail").value;
  const department = document.getElementById("addDepartment").value;
  const role = document.getElementById("addRole").value;
  const joiningDate = document.getElementById("addJoiningDate").value;
  const salary = document.getElementById("addSalary").value;
  const status = document.getElementById("addStatus").value;

  if (
    !empId ||
    !name ||
    !email ||
    !department ||
    !role ||
    !joiningDate ||
    !salary
  ) {
    showAlert("Please fill all fields!", "danger");
    return;
  }

  // Send data to Flask backend
  fetch("/add_employee", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      emp_id: empId,
      name: name,
      email: email,
      department: department,
      role: role,
      joining_date: joiningDate,
      salary: salary,
      status: status,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        showAlert("Employee added successfully!", "success");
        // Optionally update the table in the frontend
        document.getElementById("addEmployeeForm").reset();
        bootstrap.Modal.getInstance(
          document.getElementById("addEmployeeModal")
        ).hide();
        location.reload(); // reload to fetch updated table from backend
      } else {
        showAlert("Failed to add employee", "danger");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      showAlert("Error adding employee", "danger");
    });
}

// Edit employee
function editEmployee(button) {
  const row = button.closest("tr");
  const cells = row.cells;

  // Get the database ID from data attribute
  const id = row.dataset.dbId;
  document.getElementById("editEmpIdHidden").value = id;

  document.getElementById("editEmpId").value = cells[0].textContent;
  document.getElementById("editName").value = cells[1].textContent;
  document.getElementById("editEmail").value = cells[2].textContent;
  document.getElementById("editDepartment").value = cells[3].textContent;
  document.getElementById("editRole").value = cells[4].textContent;
  document.getElementById("editJoiningDate").value = cells[5].textContent;
  document.getElementById("editSalary").value = cells[6].textContent.replace(
    /[₹,]/g,
    ""
  );
  document.getElementById("editStatus").value = cells[7].textContent.trim();

  const modal = new bootstrap.Modal(
    document.getElementById("editEmployeeModal")
  );
  modal.show();
}

// Update employee
function updateEmployee() {
  const id = document.getElementById("editEmpIdHidden").value; // DB id
  const name = document.getElementById("editName").value;
  const email = document.getElementById("editEmail").value;
  const department = document.getElementById("editDepartment").value;
  const role = document.getElementById("editRole").value;
  const joiningDate = document.getElementById("editJoiningDate").value;
  const salary = document.getElementById("editSalary").value;
  const status = document.getElementById("editStatus").value;

  if (
    !id ||
    !name ||
    !email ||
    !department ||
    !role ||
    !joiningDate ||
    !salary
  ) {
    showAlert("Please fill all fields!", "danger");
    return;
  }

  fetch(`/update_employee/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: name,
      email: email,
      department: department,
      role: role,
      joining_date: joiningDate,
      salary: salary,
      status: status,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.message) {
        showAlert(data.message, "success");
        bootstrap.Modal.getInstance(
          document.getElementById("editEmployeeModal")
        ).hide();
        updateDashboard();
        updateChart();
        location.reload(); // reload table with updated data
        loadSalaryChart();
      } else {
        showAlert("Failed to update employee", "danger");
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      showAlert("Error updating employee", "danger");
    });
}

// Delete employee
function deleteEmployee(button) {
  if (confirm("Are you sure you want to delete this employee?")) {
    const row = button.closest("tr");
    const empId = row.getAttribute("data-db-id"); // Flask database ID

    fetch(`/delete_employee/${empId}`, {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
    })
      .then((response) =>
        response
          .json()
          .then((data) => ({ status: response.status, body: data }))
      )
      .then(({ status, body }) => {
        if (status >= 200 && status < 300) {
          row.remove();
          loadSalaryChart();
          showAlert(
            body.message || "Employee deleted successfully!",
            "success"
          );
          updateDashboard();
          updateChart();
        } else {
          showAlert(body.message || "Failed to delete employee!", "danger");
        }
      })
      .catch((error) => {
        console.error("Error:", error);
        showAlert("Error deleting employee!", "danger");
      });
  }
}
