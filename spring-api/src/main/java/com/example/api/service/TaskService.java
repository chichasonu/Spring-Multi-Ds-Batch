package com.example.api.service;

import com.example.api.dto.TaskDTO;
import com.example.api.model.Project;
import com.example.api.model.Task;
import com.example.api.model.Task.TaskPriority;
import com.example.api.model.Task.TaskStatus;
import com.example.api.repository.ProjectRepository;
import com.example.api.repository.TaskRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@Transactional
public class TaskService {

    private final TaskRepository taskRepository;
    private final ProjectRepository projectRepository;

    public TaskService(TaskRepository taskRepository, ProjectRepository projectRepository) {
        this.taskRepository = taskRepository;
        this.projectRepository = projectRepository;
    }

    public Task createTask(TaskDTO dto) {
        Task task = new Task();
        task.setTitle(dto.getTitle());
        task.setDescription(dto.getDescription());
        if (dto.getStatus() != null) {
            task.setStatus(TaskStatus.valueOf(dto.getStatus().toUpperCase()));
        }
        if (dto.getPriority() != null) {
            task.setPriority(TaskPriority.valueOf(dto.getPriority().toUpperCase()));
        }
        task.setAssignee(dto.getAssignee());
        if (dto.getProjectId() != null) {
            Project project = projectRepository.findById(dto.getProjectId())
                    .orElseThrow(() -> new IllegalArgumentException("Project not found: " + dto.getProjectId()));
            task.setProject(project);
        }
        return taskRepository.save(task);
    }

    public List<Task> getAllTasks() {
        return taskRepository.findAll();
    }

    public Task getTaskById(Long id) {
        return taskRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Task not found: " + id));
    }

    public Task updateTask(Long id, TaskDTO dto) {
        Task task = getTaskById(id);
        if (dto.getTitle() != null) task.setTitle(dto.getTitle());
        if (dto.getDescription() != null) task.setDescription(dto.getDescription());
        if (dto.getStatus() != null) task.setStatus(TaskStatus.valueOf(dto.getStatus().toUpperCase()));
        if (dto.getPriority() != null) task.setPriority(TaskPriority.valueOf(dto.getPriority().toUpperCase()));
        if (dto.getAssignee() != null) task.setAssignee(dto.getAssignee());
        if (dto.getProjectId() != null) {
            Project project = projectRepository.findById(dto.getProjectId())
                    .orElseThrow(() -> new IllegalArgumentException("Project not found: " + dto.getProjectId()));
            task.setProject(project);
        }
        return taskRepository.save(task);
    }

    public void deleteTask(Long id) {
        taskRepository.deleteById(id);
    }

    public List<Task> getTasksByStatus(String status) {
        return taskRepository.findByStatus(TaskStatus.valueOf(status.toUpperCase()));
    }

    public List<Task> getTasksByPriority(String priority) {
        return taskRepository.findByPriority(TaskPriority.valueOf(priority.toUpperCase()));
    }

    public List<Task> getTasksByAssignee(String assignee) {
        return taskRepository.findByAssignee(assignee);
    }

    public List<Task> searchTasks(String keyword) {
        return taskRepository.searchByKeyword(keyword);
    }

    public Map<String, Long> getTaskStats() {
        Map<String, Long> stats = new LinkedHashMap<>();
        for (Object[] row : taskRepository.countByStatusGroup()) {
            stats.put(((TaskStatus) row[0]).name(), (Long) row[1]);
        }
        stats.put("TOTAL", taskRepository.count());
        return stats;
    }
}
