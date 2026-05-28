package com.example.api.repository;

import com.example.api.model.KnowledgeArticle;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;
import java.util.List;

@Repository
public interface KnowledgeArticleRepository extends JpaRepository<KnowledgeArticle, Long> {

    List<KnowledgeArticle> findByCategory(String category);

    @Query("SELECT a FROM KnowledgeArticle a WHERE LOWER(a.title) LIKE LOWER(CONCAT('%', :keyword, '%')) " +
           "OR LOWER(a.content) LIKE LOWER(CONCAT('%', :keyword, '%')) " +
           "OR LOWER(a.tags) LIKE LOWER(CONCAT('%', :keyword, '%'))")
    List<KnowledgeArticle> searchByKeyword(@Param("keyword") String keyword);
}
