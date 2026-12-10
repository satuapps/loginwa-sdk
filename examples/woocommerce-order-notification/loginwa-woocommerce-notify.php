<?php
/**
 * Plugin Name: LoginWA WooCommerce Order Notifications
 * Plugin URI:  https://loginwa.com/integrations
 * Description: Sends automatic WhatsApp order status updates to WooCommerce customers via the LoginWA API.
 * Version:     1.0.0
 * Author:      LoginWA
 * Author URI:  https://loginwa.com
 * License:     MIT
 *
 * Setup:
 *   1. Copy this file to wp-content/mu-plugins/loginwa-woocommerce-notify.php
 *      (or paste the functions/hook into a Code Snippets plugin).
 *   2. Add your LoginWA secret API key to wp-config.php:
 *        define('LOGINWA_API_KEY', 'YOUR_LOGINWA_SECRET_KEY');
 *        define('LOGINWA_DEFAULT_COUNTRY_CODE', '62'); // optional, defaults to 62
 *        define('LOGINWA_DEVICE_ID', '');              // optional, pin a specific device
 *   3. Connect your WhatsApp number in the LoginWA dashboard: https://loginwa.com/welcome
 *
 * Docs: https://loginwa.com/docs
 */

if (! defined('ABSPATH')) {
    exit;
}

/**
 * Normalize a WooCommerce billing phone number into international digits.
 */
function loginwa_wc_normalize_phone(string $phone, string $default_country_code = '62'): string
{
    $digits = preg_replace('/\D+/', '', $phone);
    if (! is_string($digits) || $digits === '') {
        return '';
    }

    if (str_starts_with($digits, '00')) {
        $digits = substr($digits, 2);
    } elseif (str_starts_with($digits, '0') && $default_country_code !== '') {
        $digits = ltrim($default_country_code, '+') . substr($digits, 1);
    }

    return $digits;
}

/**
 * Build a WhatsApp notification message for supported WooCommerce order statuses.
 *
 * Return an empty string via the `loginwa_wc_order_message` filter to skip sending.
 *
 * @param WC_Order $order
 */
function loginwa_wc_build_order_message($order, string $new_status): string
{
    $site_name = wp_specialchars_decode(get_bloginfo('name'), ENT_QUOTES);
    $customer  = trim((string) $order->get_billing_first_name());
    $greeting  = $customer !== '' ? "Hi {$customer}," : 'Hi,';
    $order_num = $order->get_order_number();
    $total     = html_entity_decode(wp_strip_all_tags($order->get_formatted_order_total()), ENT_QUOTES, 'UTF-8');

    $templates = [
        'on-hold'    => "{$greeting} we received your order #{$order_num} ({$total}) at {$site_name}. We will confirm once payment is verified.",
        'processing' => "{$greeting} payment for order #{$order_num} ({$total}) at {$site_name} is confirmed. We are preparing your order now.",
        'completed'  => "{$greeting} your order #{$order_num} from {$site_name} is complete. Thank you for shopping with us!",
        'cancelled'  => "{$greeting} your order #{$order_num} at {$site_name} has been cancelled. Reply here if you need help.",
        'refunded'   => "{$greeting} a refund has been issued for order #{$order_num} ({$total}) at {$site_name}.",
    ];

    $message = $templates[$new_status] ?? '';

    /**
     * Filter the outgoing WhatsApp message for a WooCommerce order status change.
     *
     * @param string   $message    Plain-text WhatsApp message (empty skips sending).
     * @param WC_Order $order      WooCommerce order instance.
     * @param string   $new_status New WooCommerce order status slug.
     */
    return (string) apply_filters('loginwa_wc_order_message', $message, $order, $new_status);
}

/**
 * Send a WhatsApp notification when a WooCommerce order changes status.
 *
 * @param int           $order_id
 * @param string        $old_status
 * @param string        $new_status
 * @param WC_Order|null $order
 */
function loginwa_wc_notify_order_status_changed(int $order_id, string $old_status, string $new_status, $order = null): void
{
    if ($old_status === $new_status) {
        return;
    }

    $api_key = defined('LOGINWA_API_KEY')
        ? (string) LOGINWA_API_KEY
        : (string) getenv('LOGINWA_API_KEY');

    if ($api_key === '') {
        return;
    }

    if (! ($order instanceof WC_Order) && function_exists('wc_get_order')) {
        $order = wc_get_order($order_id);
    }

    if (! ($order instanceof WC_Order)) {
        return;
    }

    $country_code = defined('LOGINWA_DEFAULT_COUNTRY_CODE')
        ? (string) LOGINWA_DEFAULT_COUNTRY_CODE
        : '62';

    $phone = loginwa_wc_normalize_phone((string) $order->get_billing_phone(), $country_code);
    if ($phone === '') {
        return;
    }

    $message = trim(loginwa_wc_build_order_message($order, $new_status));
    if ($message === '') {
        return;
    }

    $base_url = defined('LOGINWA_API_BASE_URL')
        ? rtrim((string) LOGINWA_API_BASE_URL, '/')
        : 'https://api.loginwa.com';

    $payload = [
        'phone'   => $phone,
        'type'    => 'text',
        'message' => $message,
        'meta'    => [
            'source'     => 'woocommerce',
            'order_id'   => $order->get_id(),
            'old_status' => $old_status,
            'new_status' => $new_status,
        ],
    ];

    if (defined('LOGINWA_DEVICE_ID') && (string) LOGINWA_DEVICE_ID !== '') {
        $payload['device_id'] = (string) LOGINWA_DEVICE_ID;
    }

    $response = wp_remote_post(
        $base_url . '/api/v1/messages/send',
        [
            'timeout' => 10,
            'headers' => [
                'Authorization' => 'Bearer ' . $api_key,
                'Content-Type'  => 'application/json',
                'Accept'        => 'application/json',
            ],
            'body' => wp_json_encode($payload),
        ]
    );

    if (! function_exists('wc_get_logger')) {
        return;
    }

    $logger = wc_get_logger();
    if (is_wp_error($response)) {
        $logger->error(
            sprintf('LoginWA order #%d error: %s', $order->get_id(), $response->get_error_message()),
            ['source' => 'loginwa']
        );
        return;
    }

    $status_code = (int) wp_remote_retrieve_response_code($response);
    if ($status_code >= 400) {
        $logger->warning(
            sprintf(
                'LoginWA order #%d returned HTTP %d: %s',
                $order->get_id(),
                $status_code,
                wp_remote_retrieve_body($response)
            ),
            ['source' => 'loginwa']
        );
    }
}

add_action('woocommerce_order_status_changed', 'loginwa_wc_notify_order_status_changed', 10, 4);
