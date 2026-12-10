<?php

namespace App\Http\Controllers;

use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;

/**
 * Minimal Laravel controller for WhatsApp OTP login via LoginWA.
 *
 * Add to .env:
 *   LOGINWA_SECRET_KEY=sec_your_key_here
 *
 * Routes (routes/api.php):
 *   Route::post('/otp/start', [WhatsAppOtpController::class, 'start']);
 *   Route::post('/otp/verify', [WhatsAppOtpController::class, 'verify']);
 */
class WhatsAppOtpController extends Controller
{
    public function start(Request $request): JsonResponse
    {
        $data = $request->validate([
            'phone' => ['required', 'string', 'min:8', 'max:20'],
        ]);

        $response = Http::timeout(10)
            ->withToken((string) config('services.loginwa.secret_key', env('LOGINWA_SECRET_KEY')))
            ->post('https://api.loginwa.com/api/v1/auth/start', [
                'phone' => $data['phone'],
                'message_template' => 'Your login code is {code}. Valid for {ttl} minutes.',
            ]);

        return response()->json($response->json(), $response->status());
    }

    public function verify(Request $request): JsonResponse
    {
        $data = $request->validate([
            'session_id' => ['required', 'string'],
            'otp_code' => ['required', 'string', 'min:4', 'max:8'],
        ]);

        $response = Http::timeout(10)
            ->withToken((string) config('services.loginwa.secret_key', env('LOGINWA_SECRET_KEY')))
            ->post('https://api.loginwa.com/api/v1/auth/verify', [
                'session_id' => $data['session_id'],
                'otp_code' => $data['otp_code'],
            ]);

        return response()->json($response->json(), $response->status());
    }
}
