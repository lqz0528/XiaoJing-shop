package cn.lili.modules.system.entity.dto.payment;

import lombok.Data;
import lombok.experimental.Accessors;

/**
 * 易支付（第三方聚合支付）设置
 *
 * @author Chopper
 * @since 2026-11-28
 */
@Data
@Accessors(chain = true)
public class EpayPaymentSetting {

    /**
     * 易支付网关地址，例如 https://pay.example.com
     */
    private String gatewayUrl;

    /**
     * 商户ID
     */
    private String pid;

    /**
     * 商户密钥
     */
    private String key;

    /**
     * 支付类型：wxpay（微信）、alipay（支付宝）
     */
    private String payType;

    /**
     * 设备类型：mobile / pc
     */
    private String device;

    /**
     * 异步通知地址（公网可访问），为空时按当前请求自动拼接
     */
    private String notifyUrl;

    /**
     * 支付完成后跳转地址，可为空
     */
    private String returnUrl;
}
