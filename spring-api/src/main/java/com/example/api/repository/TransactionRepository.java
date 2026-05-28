package com.example.api.repository;

import com.example.api.model.Transaction;
import com.example.api.model.Transaction.TransactionType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

@Repository
public interface TransactionRepository extends JpaRepository<Transaction, Long> {

    List<Transaction> findByTransactionDate(LocalDate date);

    List<Transaction> findByTransactionDateBetween(LocalDate start, LocalDate end);

    List<Transaction> findByType(TransactionType type);

    List<Transaction> findByCategory(String category);

    List<Transaction> findByAccountId(String accountId);

    @Query("SELECT t FROM Transaction t WHERE LOWER(t.description) LIKE LOWER(CONCAT('%', :keyword, '%')) " +
           "OR LOWER(t.counterparty) LIKE LOWER(CONCAT('%', :keyword, '%'))")
    List<Transaction> searchByKeyword(@Param("keyword") String keyword);

    @Query("SELECT t.type, SUM(t.amount) FROM Transaction t " +
           "WHERE t.transactionDate BETWEEN :start AND :end GROUP BY t.type")
    List<Object[]> sumByTypeAndDateRange(@Param("start") LocalDate start,
                                         @Param("end") LocalDate end);

    @Query("SELECT t.category, t.type, SUM(t.amount) FROM Transaction t " +
           "WHERE t.transactionDate BETWEEN :start AND :end " +
           "GROUP BY t.category, t.type ORDER BY t.category")
    List<Object[]> sumByCategoryTypeAndDateRange(@Param("start") LocalDate start,
                                                  @Param("end") LocalDate end);

    @Query("SELECT SUM(t.amount) FROM Transaction t " +
           "WHERE t.type = :type AND t.transactionDate BETWEEN :start AND :end")
    BigDecimal sumAmountByTypeAndDateRange(@Param("type") TransactionType type,
                                           @Param("start") LocalDate start,
                                           @Param("end") LocalDate end);
}
