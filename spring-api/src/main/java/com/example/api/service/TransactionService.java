package com.example.api.service;

import com.example.api.dto.TransactionDTO;
import com.example.api.model.Transaction;
import com.example.api.model.Transaction.TransactionType;
import com.example.api.repository.TransactionRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.YearMonth;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@Transactional
public class TransactionService {

    private final TransactionRepository transactionRepository;

    public TransactionService(TransactionRepository transactionRepository) {
        this.transactionRepository = transactionRepository;
    }

    public Transaction createTransaction(TransactionDTO dto) {
        Transaction txn = new Transaction();
        txn.setType(TransactionType.valueOf(dto.getType().toUpperCase()));
        txn.setAmount(dto.getAmount());
        if (dto.getCurrency() != null) txn.setCurrency(dto.getCurrency());
        txn.setDescription(dto.getDescription());
        txn.setCategory(dto.getCategory());
        txn.setCounterparty(dto.getCounterparty());
        txn.setAccountId(dto.getAccountId());
        txn.setReferenceNumber(dto.getReferenceNumber());
        txn.setTransactionDate(LocalDate.parse(dto.getTransactionDate()));
        return transactionRepository.save(txn);
    }

    public List<Transaction> getAllTransactions() {
        return transactionRepository.findAll();
    }

    public Transaction getTransactionById(Long id) {
        return transactionRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Transaction not found: " + id));
    }

    public List<Transaction> getTransactionsByDate(String date) {
        return transactionRepository.findByTransactionDate(LocalDate.parse(date));
    }

    public List<Transaction> getTransactionsByDateRange(String startDate, String endDate) {
        return transactionRepository.findByTransactionDateBetween(
                LocalDate.parse(startDate), LocalDate.parse(endDate));
    }

    public List<Transaction> getTransactionsByType(String type) {
        return transactionRepository.findByType(TransactionType.valueOf(type.toUpperCase()));
    }

    public List<Transaction> getTransactionsByCategory(String category) {
        return transactionRepository.findByCategory(category);
    }

    public List<Transaction> searchTransactions(String keyword) {
        return transactionRepository.searchByKeyword(keyword);
    }

    public Map<String, Object> getSummaryByDateRange(String startDate, String endDate) {
        LocalDate start = LocalDate.parse(startDate);
        LocalDate end = LocalDate.parse(endDate);

        BigDecimal totalCredit = transactionRepository.sumAmountByTypeAndDateRange(
                TransactionType.CREDIT, start, end);
        BigDecimal totalDebit = transactionRepository.sumAmountByTypeAndDateRange(
                TransactionType.DEBIT, start, end);

        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("startDate", startDate);
        summary.put("endDate", endDate);
        summary.put("totalCredit", totalCredit != null ? totalCredit : BigDecimal.ZERO);
        summary.put("totalDebit", totalDebit != null ? totalDebit : BigDecimal.ZERO);
        summary.put("netBalance", (totalCredit != null ? totalCredit : BigDecimal.ZERO)
                .subtract(totalDebit != null ? totalDebit : BigDecimal.ZERO));

        List<Object[]> byCategory = transactionRepository.sumByCategoryTypeAndDateRange(start, end);
        Map<String, Map<String, BigDecimal>> categoryBreakdown = new LinkedHashMap<>();
        for (Object[] row : byCategory) {
            String category = (String) row[0];
            String type = ((TransactionType) row[1]).name();
            BigDecimal amount = (BigDecimal) row[2];
            categoryBreakdown.computeIfAbsent(category, k -> new LinkedHashMap<>())
                    .put(type, amount);
        }
        summary.put("byCategory", categoryBreakdown);
        return summary;
    }

    public Map<String, Object> getMonthlySummary(int year, int month) {
        YearMonth ym = YearMonth.of(year, month);
        String start = ym.atDay(1).toString();
        String end = ym.atEndOfMonth().toString();
        Map<String, Object> summary = getSummaryByDateRange(start, end);
        summary.put("year", year);
        summary.put("month", month);
        return summary;
    }

    public Map<String, Object> getYearlySummary(int year) {
        String start = LocalDate.of(year, 1, 1).toString();
        String end = LocalDate.of(year, 12, 31).toString();
        Map<String, Object> summary = getSummaryByDateRange(start, end);
        summary.put("year", year);
        return summary;
    }

    public void deleteTransaction(Long id) {
        transactionRepository.deleteById(id);
    }
}
