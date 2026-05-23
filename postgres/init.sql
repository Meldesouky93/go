#!/bin/bash
set -e

echo "Starting PostgreSQL initialization..."

# Wait for PostgreSQL to be ready
until pg_isready -U "$POSTGRES_USER"; do
  echo "Waiting for PostgreSQL..."
  sleep 1
done

echo "PostgreSQL is ready"
