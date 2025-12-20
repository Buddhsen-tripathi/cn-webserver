#!/usr/bin/env python3
import sys

data = sys.stdin.read()

print("Content-Type: text/plain; charset=utf-8")
print()
print("Echo:")
print(data)
