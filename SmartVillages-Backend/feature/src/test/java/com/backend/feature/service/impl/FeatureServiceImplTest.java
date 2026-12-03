package com.backend.feature.service.impl;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.backend.common.exception.BusinessException;
import com.backend.common.support.AuthUserQueryService;
import com.backend.common.utils.RedisDistributedLock;
import com.backend.common.utils.RedisJsonCacheTool;
import com.backend.feature.entity.FeatureEntity;
import com.backend.feature.mapper.FeatureMapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.Spy;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class FeatureServiceImplTest {

  @Mock private RedisDistributedLock redisDistributedLock;
  @Mock private RedisJsonCacheTool redisJsonCacheTool;
  @Mock private AuthUserQueryService authUserQueryService;
  @Mock private FeatureMapper featureMapper;
  @Mock private ObjectMapper objectMapper;
  @Mock private HttpServletRequest request;

  @Spy @InjectMocks private FeatureServiceImpl featureService;

  @Test
  void bindUploadedMedia_releasesLockWhenValidationFailsAfterAcquisition() {
    FeatureEntity entity = new FeatureEntity();
    entity.setId(7);
    entity.setCreateUser(42);
    when(redisDistributedLock.tryLock(anyString(), anyString()))
        .thenReturn(true);
    doReturn(entity).when(featureService).getById(7L);

    assertThrows(
        BusinessException.class,
        () -> featureService.bindUploadedMedia(7L, "COVER", "https://example.test/a", "video", 42));

    verify(redisDistributedLock)
        .unlock(eq("lock:bindUpload:7"), anyString());
  }
}
