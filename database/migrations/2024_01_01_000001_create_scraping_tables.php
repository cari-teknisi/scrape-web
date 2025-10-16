<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        // Create scraping_tasks table
        Schema::create('scraping_tasks', function (Blueprint $table) {
            $table->id();
            $table->string('task_id')->unique();
            $table->string('url')->nullable();
            $table->string('method')->default('requests');
            $table->json('parameters')->nullable();
            $table->enum('status', ['pending', 'running', 'completed', 'failed'])->default('pending');
            $table->integer('total_items')->default(0);
            $table->decimal('success_rate', 5, 2)->default(0);
            $table->integer('error_count')->default(0);
            $table->decimal('processing_time', 10, 2)->default(0);
            $table->timestamp('started_at')->nullable();
            $table->timestamp('completed_at')->nullable();
            $table->timestamps();

            $table->index(['task_id', 'status']);
            $table->index(['method', 'status']);
        });

        // Create scraping_results table
        Schema::create('scraping_results', function (Blueprint $table) {
            $table->id();
            $table->string('task_id');
            $table->json('data');
            $table->string('url')->nullable();
            $table->string('selector')->nullable();
            $table->string('extracted_value')->nullable();
            $table->timestamp('extracted_at')->useCurrent();
            $table->timestamps();

            $table->foreign('task_id')->references('task_id')->on('scraping_tasks')->onDelete('cascade');
            $table->index(['task_id']);
        });

        // Create scraping_errors table
        Schema::create('scraping_errors', function (Blueprint $table) {
            $table->id();
            $table->string('task_id');
            $table->string('url')->nullable();
            $table->string('error_type')->nullable();
            $table->text('error_message');
            $table->json('error_details')->nullable();
            $table->timestamp('occurred_at')->useCurrent();
            $table->timestamps();

            $table->foreign('task_id')->references('task_id')->on('scraping_tasks')->onDelete('cascade');
            $table->index(['task_id', 'error_type']);
        });

        // Create scraping_logs table
        Schema::create('scraping_logs', function (Blueprint $table) {
            $table->id();
            $table->string('task_id');
            $table->string('level')->default('info');
            $table->string('message');
            $table->json('context')->nullable();
            $table->timestamp('logged_at')->useCurrent();
            $table->timestamps();

            $table->foreign('task_id')->references('task_id')->on('scraping_tasks')->onDelete('cascade');
            $table->index(['task_id', 'level']);
            $table->index(['logged_at']);
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('scraping_logs');
        Schema::dropIfExists('scraping_errors');
        Schema::dropIfExists('scraping_results');
        Schema::dropIfExists('scraping_tasks');
    }
};
