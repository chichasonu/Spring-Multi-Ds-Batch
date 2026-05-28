package com.example.api.service;

import com.example.api.dto.KnowledgeArticleDTO;
import com.example.api.model.KnowledgeArticle;
import com.example.api.repository.KnowledgeArticleRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.List;

@Service
@Transactional
public class KnowledgeService {

    private final KnowledgeArticleRepository articleRepository;

    public KnowledgeService(KnowledgeArticleRepository articleRepository) {
        this.articleRepository = articleRepository;
    }

    public KnowledgeArticle createArticle(KnowledgeArticleDTO dto) {
        KnowledgeArticle article = new KnowledgeArticle();
        article.setTitle(dto.getTitle());
        article.setContent(dto.getContent());
        article.setCategory(dto.getCategory());
        article.setTags(dto.getTags());
        article.setAuthor(dto.getAuthor());
        return articleRepository.save(article);
    }

    public List<KnowledgeArticle> getAllArticles() {
        return articleRepository.findAll();
    }

    public KnowledgeArticle getArticleById(Long id) {
        return articleRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Article not found: " + id));
    }

    public KnowledgeArticle updateArticle(Long id, KnowledgeArticleDTO dto) {
        KnowledgeArticle article = getArticleById(id);
        if (dto.getTitle() != null) article.setTitle(dto.getTitle());
        if (dto.getContent() != null) article.setContent(dto.getContent());
        if (dto.getCategory() != null) article.setCategory(dto.getCategory());
        if (dto.getTags() != null) article.setTags(dto.getTags());
        if (dto.getAuthor() != null) article.setAuthor(dto.getAuthor());
        return articleRepository.save(article);
    }

    public void deleteArticle(Long id) {
        articleRepository.deleteById(id);
    }

    public List<KnowledgeArticle> getArticlesByCategory(String category) {
        return articleRepository.findByCategory(category);
    }

    public List<KnowledgeArticle> searchArticles(String keyword) {
        return articleRepository.searchByKeyword(keyword);
    }
}
