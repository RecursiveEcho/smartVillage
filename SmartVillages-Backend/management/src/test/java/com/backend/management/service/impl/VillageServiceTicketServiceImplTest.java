package com.backend.management.service.impl;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.backend.common.exception.BusinessException;
import com.backend.common.utils.RedisDistributedLock;
import com.backend.common.utils.RedisJsonCacheTool;
import com.backend.management.mapper.VillageServiceTicketMapper;
import jakarta.servlet.http.HttpServletRequest;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.Spy;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class VillageServiceTicketServiceImplTest {

  @Mock private RedisDistributedLock redisDistributedLock;
  @Mock private RedisJsonCacheTool redisJsonCacheTool;
  @Mock private VillageServiceTicketMapper villageServiceTicketMapper;
  @Mock private HttpServletRequest request;

  @Spy @InjectMocks private VillageServiceTicketServiceImpl ticketService;

  @Test
  void processingServiceTicket_releasesLockWhenTicketDoesNotExist() {
    when(redisDistributedLock.tryLock(org.mockito.ArgumentMatchers.anyString(), org.mockito.ArgumentMatchers.anyString()))
        .thenReturn(true);
    doReturn(null).when(ticketService).getById(99L);

    assertThrows(
        BusinessException.class,
        () ->
            ticketService.processingServiceTicket(
                99L, new com.backend.management.dto.ServiceTicketDoneDTO(), request));

    verify(redisDistributedLock)
        .unlock(
            org.mockito.ArgumentMatchers.eq("lock:village_service_ticket:processing:99"),
            org.mockito.ArgumentMatchers.anyString());
  }
}
