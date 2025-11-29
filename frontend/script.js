// Task Analyzer Frontend JavaScript
class TaskAnalyzer {
  constructor() {
    this.tasks = [];
    this.apiBaseUrl = "http://localhost:8000/api/tasks";
    this.init();
  }

  init() {
    this.bindEvents();
    this.updateTaskCount();
  }

  bindEvents() {
    // Form submission
    document.getElementById("task-form").addEventListener("submit", (e) => {
      e.preventDefault();
      this.addTask();
    });

    // JSON import
    document.getElementById("import-json").addEventListener("click", () => {
      this.importJsonTasks();
    });

    // Clear tasks
    document.getElementById("clear-tasks").addEventListener("click", () => {
      this.clearTasks();
    });

    // Analyze tasks
    document.getElementById("analyze-tasks").addEventListener("click", () => {
      this.analyzeTasks();

      const outputSection = document.getElementById("output-section");
      outputSection.classList.remove("hidden");
      outputSection.style.display = "block"; // Just in case, but class is better

      // Scroll to results
      outputSection.scrollIntoView({ behavior: "smooth" });
    });
  }

  // Task Management
  addTask() {
    const form = document.getElementById("task-form");
    const formData = new FormData(form);

    const task = {
      title: formData.get("title").trim(),
      due_date: formData.get("due_date") || null,
      estimated_hours: parseInt(formData.get("estimated_hours")) || 1,
      importance: parseInt(formData.get("importance")) || 5,
      dependencies: this.parseDependencies(formData.get("dependencies")),
    };

    // Validation
    if (!task.title) {
      this.showMessage("Task title is required", "error");
      return;
    }

    if (task.importance < 1 || task.importance > 10) {
      this.showMessage("Importance must be between 1 and 10", "error");
      return;
    }

    if (task.estimated_hours < 1) {
      this.showMessage("Estimated hours must be at least 1", "error");
      return;
    }

    // Check for duplicate titles
    if (this.tasks.some((t) => t.title === task.title)) {
      this.showMessage("Task with this title already exists", "error");
      return;
    }

    this.tasks.push(task);
    this.updateTaskList();
    this.updateTaskCount();
    form.reset();
    this.showMessage("Task added successfully", "success");
  }

  parseDependencies(dependenciesStr) {
    if (!dependenciesStr) return [];
    return dependenciesStr
      .split(",")
      .map((dep) => dep.trim())
      .filter((dep) => dep.length > 0);
  }

  importJsonTasks() {
    const jsonInput = document.getElementById("json-input");
    const jsonText = jsonInput.value.trim();

    if (!jsonText) {
      this.showMessage("Please enter JSON data", "error");
      return;
    }

    try {
      const importedTasks = JSON.parse(jsonText);

      if (!Array.isArray(importedTasks)) {
        this.showMessage("JSON must be an array of tasks", "error");
        return;
      }

      // Validate each task
      const validTasks = [];
      for (const task of importedTasks) {
        if (!task.title || typeof task.title !== "string") {
          this.showMessage("Each task must have a valid title", "error");
          return;
        }

        const validTask = {
          title: task.title.trim(),
          due_date: task.due_date || null,
          estimated_hours: parseInt(task.estimated_hours) || 1,
          importance: parseInt(task.importance) || 5,
          dependencies: Array.isArray(task.dependencies)
            ? task.dependencies
            : [],
        };

        // Check for duplicates
        if (
          this.tasks.some((t) => t.title === validTask.title) ||
          validTasks.some((t) => t.title === validTask.title)
        ) {
          this.showMessage(`Duplicate task title: ${validTask.title}`, "error");
          return;
        }

        validTasks.push(validTask);
      }

      this.tasks.push(...validTasks);
      this.updateTaskList();
      this.updateTaskCount();
      jsonInput.value = "";
      this.showMessage(
        `${validTasks.length} tasks imported successfully`,
        "success",
      );
    } catch (error) {
      this.showMessage("Invalid JSON format", "error");
    }
  }

  removeTask(index) {
    this.tasks.splice(index, 1);
    this.updateTaskList();
    this.updateTaskCount();
    this.showMessage("Task removed", "info");
  }

  clearTasks() {
    if (this.tasks.length === 0) {
      this.showMessage("No tasks to clear", "info");
      return;
    }

    if (confirm("Are you sure you want to clear all tasks?")) {
      this.tasks = [];
      this.updateTaskList();
      this.updateTaskCount();
      this.hideResults();
      this.showMessage("All tasks cleared", "info");
    }
  }

  updateTaskList() {
    const taskList = document.getElementById("task-list");

    if (this.tasks.length === 0) {
      taskList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">📝</div>
                    <div class="empty-state-text">No tasks added yet</div>
                    <div class="empty-state-subtext">Add tasks using the form above or import JSON</div>
                </div>
            `;
      return;
    }

    taskList.innerHTML = this.tasks
      .map(
        (task, index) => `
            <div class="task-item">
                <div class="task-info">
                    <div class="task-title">${this.escapeHtml(task.title)}</div>
                    <div class="task-details">
                        ${task.due_date ? `<span>📅 ${task.due_date}</span>` : ""}
                        <span>⏱️ ${task.estimated_hours}h</span>
                        <span>⭐ ${task.importance}/10</span>
                        ${task.dependencies.length > 0 ? `<span>🔗 ${task.dependencies.length} deps</span>` : ""}
                    </div>
                </div>
                <button class="task-remove" onclick="taskAnalyzer.removeTask(${index})">Remove</button>
            </div>
        `,
      )
      .join("");
  }

  updateTaskCount() {
    document.getElementById("task-count").textContent = this.tasks.length;
  }

  // API Communication
  async analyzeTasks() {
    if (this.tasks.length === 0) {
      this.showMessage("Please add some tasks first", "error");
      return;
    }

    const analyzeBtn = document.getElementById("analyze-tasks");
    const btnText = analyzeBtn.querySelector(".btn-text");
    const spinner = analyzeBtn.querySelector(".loading-spinner");

    // Show loading state
    analyzeBtn.disabled = true;
    btnText.style.display = "none";
    spinner.style.display = "inline-block";

    try {
      const strategy = this.getSelectedStrategy();
      const weights = this.getStrategyWeights(strategy);

      // Call analyze API
      const analyzeResponse = await fetch(`${this.apiBaseUrl}/analyze/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          tasks: this.tasks,
          weights: weights,
        }),
      });

      if (!analyzeResponse.ok) {
        throw new Error(`HTTP error! status: ${analyzeResponse.status}`);
      }

      const analyzedTasks = await analyzeResponse.json();

      // Call suggest API (no parameters needed now)
      const suggestResponse = await fetch(`${this.apiBaseUrl}/suggest/`);

      if (!suggestResponse.ok) {
        throw new Error(`HTTP error! status: ${suggestResponse.status}`);
      }

      const suggestions = await suggestResponse.json();

      // Display results
      this.displayResults(analyzedTasks, suggestions);
      this.showMessage("Tasks analyzed successfully!", "success");
    } catch (error) {
      console.error("Error analyzing tasks:", error);
      this.showMessage(
        "Error analyzing tasks. Please check your connection and try again.",
        "error",
      );
    } finally {
      // Reset button state
      analyzeBtn.disabled = false;
      btnText.style.display = "inline";
      spinner.style.display = "none";
    }
  }

  getSelectedStrategy() {
    const selectedStrategy = document.querySelector(
      'input[name="strategy"]:checked',
    );
    return selectedStrategy ? selectedStrategy.value : "smart_balance";
  }

  getStrategyWeights(strategy) {
    const strategies = {
      smart_balance: {
        urgency: 0.4,
        importance: 0.3,
        effort: 0.15,
        dependencies: 0.15,
      },
      fastest_wins: {
        urgency: 0.2,
        importance: 0.2,
        effort: 0.5,
        dependencies: 0.1,
      },
      high_impact: {
        urgency: 0.1,
        importance: 0.7,
        effort: 0.1,
        dependencies: 0.1,
      },
      deadline_driven: {
        urgency: 0.7,
        importance: 0.2,
        effort: 0.05,
        dependencies: 0.05,
      },
    };

    return strategies[strategy] || strategies.smart_balance;
  }

  // Results Display
  displayResults(analyzedTasks, suggestions) {
    this.displaySuggestions(suggestions);
    this.displayAllTasks(analyzedTasks);
    this.showResults();
  }

  displaySuggestions(suggestions) {
    const suggestionsList = document.getElementById("suggestions-list");

    if (!suggestions.top_tasks || suggestions.top_tasks.length === 0) {
      suggestionsList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">🎯</div>
                    <div class="empty-state-text">No suggestions available</div>
                </div>
            `;
      return;
    }

    suggestionsList.innerHTML = suggestions.top_tasks
      .map((item, index) => {
        const task = item.task;
        const priorityClass = this.getPriorityClass(task.score);

        return `
                <div class="suggestion-card ${priorityClass}">
                    <div class="card-header">
                        <div class="card-title">#${index + 1} ${this.escapeHtml(task.title)}</div>
                        <div class="priority-score">${task.score}</div>
                    </div>
                    <div class="card-details">
                        ${task.due_date ? `<div class="detail-item"><span class="detail-icon">📅</span> Due: ${task.due_date}</div>` : ""}
                        <div class="detail-item"><span class="detail-icon">⏱️</span> ${task.estimated_hours} hours</div>
                        <div class="detail-item"><span class="detail-icon">⭐</span> Importance: ${task.importance}/10</div>
                        ${task.dependencies.length > 0 ? `<div class="detail-item"><span class="detail-icon">🔗</span> ${task.dependencies.length} dependencies</div>` : ""}
                    </div>
                    <div class="explanation">
                        <strong>Why this task:</strong> ${this.escapeHtml(item.reason)}
                    </div>
                </div>
            `;
      })
      .join("");
  }

  displayAllTasks(analyzedTasks) {
    const resultsList = document.getElementById("results-list");

    if (!analyzedTasks || analyzedTasks.length === 0) {
      resultsList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">📋</div>
                    <div class="empty-state-text">No results available</div>
                </div>
            `;
      return;
    }

    resultsList.innerHTML = analyzedTasks
      .map((task, index) => {
        const priorityClass = this.getPriorityClass(task.score);

        return `
                <div class="result-card ${priorityClass}">
                    <div class="card-header">
                        <div class="card-title">#${index + 1} ${this.escapeHtml(task.title)}</div>
                        <div class="priority-score">${task.score}</div>
                    </div>
                    <div class="card-details">
                        ${task.due_date ? `<div class="detail-item"><span class="detail-icon">📅</span> Due: ${task.due_date}</div>` : ""}
                        <div class="detail-item"><span class="detail-icon">⏱️</span> ${task.estimated_hours} hours</div>
                        <div class="detail-item"><span class="detail-icon">⭐</span> Importance: ${task.importance}/10</div>
                        ${task.dependencies.length > 0 ? `<div class="detail-item"><span class="detail-icon">🔗</span> Dependencies: ${task.dependencies.join(", ")}</div>` : ""}
                        ${task.cycle_penalty ? `<div class="detail-item"><span class="detail-icon">⚠️</span> Circular dependency detected</div>` : ""}
                    </div>
                    <div class="explanation">
                        <strong>Priority reasoning:</strong> ${this.escapeHtml(task.explanation)}
                    </div>
                </div>
            `;
      })
      .join("");
  }

  getPriorityClass(score) {
    if (score >= 7) return "priority-high";
    if (score >= 4) return "priority-medium";
    return "priority-low";
  }

  showResults() {
    const outputSection = document.getElementById("output-section");
    outputSection.style.display = "block";
    outputSection.scrollIntoView({ behavior: "smooth" });
  }

  hideResults() {
    const outputSection = document.getElementById("output-section");
    outputSection.style.display = "none";
  }

  // Utility Functions
  escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  showMessage(message, type = "info") {
    const messageContainer = document.getElementById("message-container");

    const messageElement = document.createElement("div");
    messageElement.className = `message message-${type}`;
    messageElement.textContent = message;

    messageContainer.appendChild(messageElement);

    // Auto-remove after 5 seconds
    setTimeout(() => {
      if (messageElement.parentNode) {
        messageElement.parentNode.removeChild(messageElement);
      }
    }, 5000);

    // Allow manual removal by clicking
    messageElement.addEventListener("click", () => {
      if (messageElement.parentNode) {
        messageElement.parentNode.removeChild(messageElement);
      }
    });
  }

  // Sample data for testing
  loadSampleData() {
    const sampleTasks = [
      {
        title: "Fix critical bug in payment system",
        due_date: "2024-12-01",
        estimated_hours: 4,
        importance: 9,
        dependencies: [],
      },
      {
        title: "Write unit tests for user authentication",
        due_date: "2024-12-05",
        estimated_hours: 6,
        importance: 7,
        dependencies: ["Fix critical bug in payment system"],
      },
      {
        title: "Update documentation",
        due_date: "2024-12-10",
        estimated_hours: 2,
        importance: 4,
        dependencies: [],
      },
      {
        title: "Implement new feature request",
        due_date: "2024-12-15",
        estimated_hours: 12,
        importance: 6,
        dependencies: ["Write unit tests for user authentication"],
      },
      {
        title: "Code review for team member",
        due_date: null,
        estimated_hours: 1,
        importance: 5,
        dependencies: [],
      },
    ];

    this.tasks = [...sampleTasks];
    this.updateTaskList();
    this.updateTaskCount();
    this.showMessage("Sample data loaded", "info");
  }
}

// Initialize the application
let taskAnalyzer;

document.addEventListener("DOMContentLoaded", () => {
  taskAnalyzer = new TaskAnalyzer();

  // Add sample data button for testing (can be removed in production)
  const analyzeSection = document.querySelector(".analyze-section");
  const sampleButton = document.createElement("button");
  sampleButton.type = "button";
  sampleButton.className = "btn btn-secondary";
  sampleButton.textContent = "Load Sample Data";
  sampleButton.style.marginTop = "10px";
  sampleButton.addEventListener("click", () => taskAnalyzer.loadSampleData());
  analyzeSection.appendChild(sampleButton);
});

// Handle form validation
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("task-form");
  const inputs = form.querySelectorAll("input[required]");

  inputs.forEach((input) => {
    input.addEventListener("invalid", (e) => {
      e.preventDefault();
      taskAnalyzer.showMessage(
        `Please fill in the ${input.labels[0].textContent}`,
        "error",
      );
    });
  });
});
