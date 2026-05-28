package com.example.api.controller;

import com.example.api.dto.KnowledgeArticleDTO;
import com.example.api.model.KnowledgeArticle;
import com.example.api.service.KnowledgeService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import java.util.List;

@RestController
@RequestMapping("/api/knowledge")
public class KnowledgeController {

    private final KnowledgeService knowledgeService;

    public KnowledgeController(KnowledgeService knowledgeService) {
        this.knowledgeService = knowledgeService;
    }

    @PostMapping
    public ResponseEntity<KnowledgeArticle> createArticle(@Valid @RequestBody KnowledgeArticleDTO dto) {
        return ResponseEntity.status(HttpStatus.CREATED).body(knowledgeService.createArticle(dto));
    }

    @GetMapping
    public ResponseEntity<List<KnowledgeArticle>> getAllArticles() {
        return ResponseEntity.ok(knowledgeService.getAllArticles());
    }

    @GetMapping("/{id}")
    public ResponseEntity<KnowledgeArticle> getArticleById(@PathVariable Long id) {
        return ResponseEntity.ok(knowledgeService.getArticleById(id));
    }

    @PutMapping("/{id}")
    public ResponseEntity<KnowledgeArticle> updateArticle(@PathVariable Long id,
                                                          @RequestBody KnowledgeArticleDTO dto) {
        return ResponseEntity.ok(knowledgeService.updateArticle(id, dto));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteArticle(@PathVariable Long id) {
        knowledgeService.deleteArticle(id);
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/category/{category}")
    public ResponseEntity<List<KnowledgeArticle>> getArticlesByCategory(@PathVariable String category) {
        return ResponseEntity.ok(knowledgeService.getArticlesByCategory(category));
    }

    @GetMapping("/search")
    public ResponseEntity<List<KnowledgeArticle>> searchArticles(@RequestParam String keyword) {
        return ResponseEntity.ok(knowledgeService.searchArticles(keyword));
    }
}
