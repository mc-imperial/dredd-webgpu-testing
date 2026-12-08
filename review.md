# Checking 15 generated tests by hand

For each test: (1) the comments match the bytes and the struct layout; (2) working through the shader by the WGSL spec gives the expected output; (3) nothing depends on behaviour the spec leaves open (out-of-bounds indices, overflow in f32, NaN, uninitialised values).

| # | Test | Mutant | Location | Lines |
|---|---|---|---|---|
| 1 | [`shader_5d4e50cc`](#shader_5d4e50cc) | 683027 | `nir_constant_expressions.c:48527` | 20 |
| 2 | [`shader_5681cc31`](#shader_5681cc31) | 697822 | `nir_constant_expressions.c:50885` | 17 |
| 3 | [`shader_40360bd4`](#shader_40360bd4) | 509024 | `nir_constant_expressions.c:21099` | 20 |
| 4 | [`shader_f4e6597f`](#shader_f4e6597f) | 297811 | `nir_range_analysis.c:1170` | 15 |
| 5 | [`shader_c73381b3`](#shader_c73381b3) | 297980 | `nir_range_analysis.c:1178` | 15 |
| 6 | [`shader_1d7bc64c`](#shader_1d7bc64c) | 289480 | `nir_range_analysis.c:418` | 24 |
| 7 | [`shader_25efc668`](#shader_25efc668) | 288015 | `nir_range_analysis.c:330` | 23 |
| 8 | [`shader_8edd7c18`](#shader_8edd7c18) | 288853 | `nir_range_analysis.c:373` | 28 |
| 9 | [`shader_5abbd6a4`](#shader_5abbd6a4) | 287978 | `nir_range_analysis.c:327` | 28 |
| 10 | [`shader_8b9bbf3c`](#shader_8b9bbf3c) | 769764 | `nir_constant_expressions.c:64867` | 17 |
| 11 | [`shader_9ce0702f`](#shader_9ce0702f) | 329007 | `nir_split_vars.c:1644` | 15 |
| 12 | [`shader_dca1ca32`](#shader_dca1ca32) | 289093 | `nir_range_analysis.c:390` | 30 |
| 13 | [`shader_06fa4e75`](#shader_06fa4e75) | 221891 | `nir_opt_loop_unroll.c:1121` | 37 |
| 14 | [`shader_97896134`](#shader_97896134) | 288084 | `nir_range_analysis.c:333` | 39 |
| 15 | [`shader_7fd1ec1a`](#shader_7fd1ec1a) | 326839 | `nir_split_vars.c:1098` | 35 |

---

## 1. shader_5d4e50cc

Mutant 683027, `src/compiler/nir/nir_constant_expressions.c`, line 48527, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at compiler/nir/nir_constant_expressions.c, 48527:24--48527:25

Original expression:

0

Replacement expression:

1
```

**Shader**

```wgsl
struct S {
    a: vec4<i32>,
}

struct StorageBuffer {
    a: vec2<i32>,
    c: vec2<i32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<workgroup> v: S;

@compute
@workgroup_size(1i)
fn main() {
    ((v).a).x = 2i;
    (v).a = abs(select(vec4<i32>(), v.a, true));
    s_output = StorageBuffer(vec2<i32>(), vec2<i32>(v.a.x));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = (0, 0), c = (2, 2)
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 8 | u32=2 i32=2 f32=2.80259693e-45 | u32=4294967294 i32=-2 f32=nan |
| 0:1 | 12 | u32=2 i32=2 f32=2.80259693e-45 | u32=4294967294 i32=-2 f32=nan |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 2. shader_5681cc31

Mutant 697822, `src/compiler/nir/nir_constant_expressions.c`, line 50885, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at compiler/nir/nir_constant_expressions.c, 50885:34--50885:48

Original expression:

num_components

Replacement expression:

1
```

**Shader**

```wgsl
struct S {
    a: i32,
}

struct StorageBuffer {
    a: vec4<i32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<private> v: S;

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(vec4<i32>(select(vec4<i32>(), vec4<i32>(2i, 7i, v.a, 5i) | vec4<i32>(7i), true).wzw.x));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = (7, 7, 7, 7)
  bytes [7, 0, 0, 0, 7, 0, 0, 0, 7, 0, 0, 0, 7, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=7 i32=7 f32=9.80908925e-45 | u32=0 i32=0 f32=0 |
| 0:1 | 4 | u32=7 i32=7 f32=9.80908925e-45 | u32=0 i32=0 f32=0 |
| 0:1 | 8 | u32=7 i32=7 f32=9.80908925e-45 | u32=0 i32=0 f32=0 |
| 0:1 | 12 | u32=7 i32=7 f32=9.80908925e-45 | u32=0 i32=0 f32=0 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 3. shader_40360bd4

Mutant 509024, `src/compiler/nir/nir_constant_expressions.c`, line 21099, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at compiler/nir/nir_constant_expressions.c, 21099:43--21099:83

Original expression:

(src0.y == src1.y) && (src0.x == src1.x)

Replacement expression:

~ ((src0.y == src1.y) && (src0.x == src1.x))
```

**Shader**

```wgsl
struct StorageBuffer {
    a: vec3<i32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<private> LOOP_COUNTERS: array<u32, 1>;

@compute
@workgroup_size(1i)
fn main() {
    loop {
        if (LOOP_COUNTERS[0u] >= 1u) {
            break;
        }
        (LOOP_COUNTERS)[0u] = LOOP_COUNTERS[0u] + 1u;
        return;
    }
    s_output = StorageBuffer(vec3<i32>(5i));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = (0, 0, 0) (padding bytes are 0)
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=0 i32=0 f32=0 | u32=5 i32=5 f32=7.00649232e-45 |
| 0:1 | 4 | u32=0 i32=0 f32=0 | u32=5 i32=5 f32=7.00649232e-45 |
| 0:1 | 8 | u32=0 i32=0 f32=0 | u32=5 i32=5 f32=7.00649232e-45 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 4. shader_f4e6597f

Mutant 297811, `src/compiler/nir/nir_range_analysis.c`, line 1170, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at src/compiler/nir/nir_range_analysis.c, 1170:11--1170:12

Original expression:

r

Replacement expression:

-- r
```

**Shader**

```wgsl
struct StorageBuffer {
    c: mat3x4<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn f(v: vec4<f32>) -> vec4<f32> {
    return select(v, vec4<f32>(10f), any((abs(v) < vec4<f32>(0.1f))) || any(abs(v) >= vec4<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(mat3x4<f32>(vec4<f32>(), vec4<f32>(), f(round(f(-f(-vec4<f32>()))))));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: c = ((0, 0, 0, 0), (0, 0, 0, 0), (-10, -10, -10, -10))
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 193, 0, 0, 32, 193, 0, 0, 32, 193, 0, 0, 32, 193]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 32 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 36 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 40 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 44 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 5. shader_c73381b3

Mutant 297980, `src/compiler/nir/nir_range_analysis.c`, line 1178, in `no_input.spec.ts`.

**Mutation**

```
Replace binary operator expression at src/compiler/nir/nir_range_analysis.c, 1178:13--1178:54

Original binary operator expression:

r |= FP_CLASS_POS_ZERO | FP_CLASS_POS_ONE

Replacement expression:

r %= (FP_CLASS_POS_ZERO | FP_CLASS_POS_ONE)
```

**Shader**

```wgsl
struct StorageBuffer {
    a: vec3<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn f(v: vec3<f32>) -> vec3<f32> {
    return select(v, vec3<f32>(10f), any((abs(v) < vec3<f32>(0.1f))) || any(abs(v) >= vec3<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main(@builtin(local_invocation_id) builtin_local_invocation_id: vec3<u32>) {
    s_output = StorageBuffer(f(round(f(vec3<f32>(7f) + mat4x4<f32>()[builtin_local_invocation_id.x % 4u].x))));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = (7, 7, 7) (padding bytes are 0)
  bytes [0, 0, 224, 64, 0, 0, 224, 64, 0, 0, 224, 64, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=1088421888 i32=1088421888 f32=7 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 4 | u32=1088421888 i32=1088421888 f32=7 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 8 | u32=1088421888 i32=1088421888 f32=7 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 6. shader_1d7bc64c

Mutant 289480, `src/compiler/nir/nir_range_analysis.c`, line 418, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at src/compiler/nir/nir_range_analysis.c, 418:22--418:58

Original expression:

FP_CLASS_ANY_NEG | FP_CLASS_NEG_ZERO

Replacement expression:

~ (FP_CLASS_ANY_NEG | FP_CLASS_NEG_ZERO)
```

**Shader**

```wgsl
struct S {
    c: vec4<f32>,
}

struct StorageBuffer {
    a: vec2<f32>,
    c: vec4<i32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<workgroup> w: array<bool, 7>;

var<private> p: S = S(vec4<f32>(1000f, -8f, 2f, 3f));

fn f(v: vec4<f32>) -> vec4<f32> {
    return select(v, vec4<f32>(10f), any((abs(v) < vec4<f32>(0.1f))) || any(abs(v) >= vec4<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(f(select(vec4<f32>(), f(p.c * p.c), !w[select(abs(5i) % 7i, 0i, 5i == i32(-2147483648))])).wz, vec4<i32>());
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = (9, 4), c = (0, 0, 0, 0) (padding bytes are 0)
  bytes [0, 0, 16, 65, 0, 0, 128, 64, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=1091567616 i32=1091567616 f32=9 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 4 | u32=1082130432 i32=1082130432 f32=4 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 7. shader_25efc668

Mutant 288015, `src/compiler/nir/nir_range_analysis.c`, line 330, in `no_input.spec.ts`.

**Mutation**

```
Replace binary operator expression at src/compiler/nir/nir_range_analysis.c, 330:10--330:39

Original binary operator expression:

result |= FP_CLASS_LT_NEG_ONE

Replacement expression:

result /= FP_CLASS_LT_NEG_ONE
```

**Shader**

```wgsl
struct S {
    b: f32,
}

struct StorageBuffer {
    a: mat3x4<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn f(v: vec2<f32>) -> vec2<f32> {
    return select(v, vec2<f32>(10f), any((abs(v) < vec2<f32>(0.1f))) || any(abs(v) >= vec2<f32>(16777216f)));
}

fn g(v: vec4<f32>) -> vec4<f32> {
    return select(v, vec4<f32>(10f), any((abs(v) < vec4<f32>(0.1f))) || any(abs(v) >= vec4<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(mat3x4<f32>(vec4<f32>(), vec4<f32>(S(mat2x2<f32>(vec4<f32>(1f, 1f, 1f, 1f).yx, f(f(-vec4<f32>().wz) * g(sign(g(-vec4<f32>(6f)))).zx))[select(abs(5i) % 2i, 0i, 5i == i32(-2147483648))].x).b), vec4<f32>()));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = ((0, 0, 0, 0), (-10, -10, -10, -10), (0, 0, 0, 0))
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 193, 0, 0, 32, 193, 0, 0, 32, 193, 0, 0, 32, 193, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 16 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 20 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 24 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 28 | u32=3240099840 i32=-1054867456 f32=-10 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 8. shader_8edd7c18

Mutant 288853, `src/compiler/nir/nir_range_analysis.c`, line 373, in `no_input.spec.ts`.

**Mutation**

```
Replace binary operator expression at src/compiler/nir/nir_range_analysis.c, 373:10--373:88

Original binary operator expression:

result |= FP_CLASS_LT_ZERO_GT_NEG_ONE | FP_CLASS_NEG_ONE | FP_CLASS_LT_NEG_ONE

Replacement expression:

result -= (FP_CLASS_LT_ZERO_GT_NEG_ONE | FP_CLASS_NEG_ONE | FP_CLASS_LT_NEG_ONE)
```

**Shader**

```wgsl
struct S {
    a: mat2x2<f32>,
}

struct StorageBuffer {
    a: vec3<u32>,
    b: mat4x2<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn g(v: vec3<f32>) -> vec3<f32> {
    return select(v, vec3<f32>(10f), any((abs(v) < vec3<f32>(0.1f))) || any(abs(v) >= vec3<f32>(16777216f)));
}

fn h(index: i32, size: i32) -> i32 {
    return select(abs(index) % size, 0i, index == i32(-2147483648));
}

fn f(v: vec2<f32>) -> vec2<f32> {
    return select(v, vec2<f32>(10f), any((abs(v) < vec2<f32>(0.1f))) || any(abs(v) >= vec2<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(vec3<u32>(), mat4x2<f32>(g(-g(-vec3<f32>())).zy, vec2<f32>(), f(f(-S().a[h(5i, 2i)]) * g(-g(-vec3<f32>())).yx), vec2<f32>()));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = (0, 0, 0), b = ((-10, -10), (0, 0), (-100, -100), (0, 0)) (padding bytes are 0)
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 193, 0, 0, 32, 193, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 200, 194, 0, 0, 200, 194, 0, 0, 0, 0, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 32 | u32=3267887104 i32=-1027080192 f32=-100 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 36 | u32=3267887104 i32=-1027080192 f32=-100 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 9. shader_5abbd6a4

Mutant 287978, `src/compiler/nir/nir_range_analysis.c`, line 327, in `no_input.spec.ts`.

**Mutation**

```
Replace binary operator expression at src/compiler/nir/nir_range_analysis.c, 327:10--327:58

Original binary operator expression:

result |= FP_CLASS_NEG_INF | FP_CLASS_LT_NEG_ONE

Replacement expression:

result ^= (FP_CLASS_NEG_INF | FP_CLASS_LT_NEG_ONE)
```

**Shader**

```wgsl
struct S {
    b: f32,
}

struct StorageBuffer {
    a: mat3x2<f32>,
    b: mat2x4<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn f(v: f32) -> f32 {
    return select(v, f32(10f), any((abs(v) < f32(0.1f))) || any(abs(v) >= f32(16777216f)));
}

fn h(v: vec3<f32>) -> vec3<f32> {
    return select(v, vec3<f32>(10f), any((abs(v) < vec3<f32>(0.1f))) || any(abs(v) >= vec3<f32>(16777216f)));
}

fn g(v: vec2<f32>) -> vec2<f32> {
    return select(v, vec2<f32>(10f), any((abs(v) < vec2<f32>(0.1f))) || any(abs(v) >= vec2<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(mat3x2<f32>(vec2<f32>(), g(h(clamp(vec3<f32>(), vec3<f32>(-9f), vec3<f32>(-6f))).xx * f(-S(f(min(mat4x2<f32>()[vec2<u32>().x % 4u].x, -5f))).b)), vec2<f32>()), mat2x4<f32>());
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = ((0, 0), (-30, -30), (0, 0)), b = ((0, 0, 0, 0), (0, 0, 0, 0)) (padding bytes are 0)
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 240, 193, 0, 0, 240, 193, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 8 | u32=3253731328 i32=-1041235968 f32=-30 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 12 | u32=3253731328 i32=-1041235968 f32=-30 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 10. shader_8b9bbf3c

Mutant 769764, `src/compiler/nir/nir_constant_expressions.c`, line 64867, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at compiler/nir/nir_constant_expressions.c, 64867:18--64867:19

Original expression:

0

Replacement expression:

-1
```

**Shader**

```wgsl
struct StorageBuffer {
    b: mat3x4<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<workgroup> wg_atomic_u32: atomic<u32>;

fn f(a: vec3<bool>) -> mat2x4<f32> {
    return mat2x4<f32>(vec4<f32>(vec4<bool>(a.xx, true, a.x)), vec4<f32>());
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(mat3x4<f32>(f(vec4<bool>(true, true, true, true).wwx)[select(abs(5i) % 2i, 0i, 5i == i32(-2147483648))], vec4<f32>(), f(vec4<bool>(true, true, true, true).wwx)[atomicLoad(&wg_atomic_u32) % 2u]));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: b = ((0, 0, 0, 0), (0, 0, 0, 0), (1, 1, 1, 1))
  bytes [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 128, 63, 0, 0, 128, 63, 0, 0, 128, 63, 0, 0, 128, 63]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 32 | u32=1065353216 i32=1065353216 f32=1 | u32=0 i32=0 f32=0 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 11. shader_9ce0702f

Mutant 329007, `src/compiler/nir/nir_split_vars.c`, line 1644, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at src/compiler/nir/nir_split_vars.c, 1644:17--1644:34

Original expression:

usage->comps_kept

Replacement expression:

0
```

**Shader**

```wgsl
struct StorageBuffer {
    b: f32,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn f(v: f32) -> f32 {
    return select(v, f32(10f), any((abs(v) < f32(0.1f))) || any(abs(v) >= f32(16777216f)));
}

@compute
@workgroup_size(1i)
fn main(@builtin(global_invocation_id) builtin_global_invocation_id: vec3<u32>) {
    s_output = StorageBuffer(f(dot(vec4<f32>(mat3x3<f32>()[builtin_global_invocation_id.x % 3u].x).xwz, vec3<f32>(1f))));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: b = 10
  bytes [0, 0, 32, 65]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=1092616192 i32=1092616192 f32=10 | u32=2143289344 i32=2143289344 f32=nan |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 12. shader_dca1ca32

Mutant 289093, `src/compiler/nir/nir_range_analysis.c`, line 390, in `uniform_input.spec.ts`.

**Mutation**

```
Replace binary operator expression at src/compiler/nir/nir_range_analysis.c, 390:13--390:40

Original binary operator expression:

result |= FP_CLASS_POS_ZERO

Replacement expression:

result &= FP_CLASS_POS_ZERO
```

**Shader**

```wgsl
struct S {
    a: vec2<f32>,
}

struct UniformBuffer {
    a: u32,
    b: vec3<i32>,
    c: vec2<u32>,
}

struct StorageBuffer {
    a: vec3<f32>,
    c: f32,
}

@group(0) @binding(0) var<uniform> u_input: UniformBuffer;

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<workgroup> v: S;

fn f(v: vec4<f32>) -> vec4<f32> {
    return select(v, vec4<f32>(10f), any((abs(v) < vec4<f32>(0.1f))) || any(abs(v) >= vec4<f32>(16777216f)));
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(mat4x4<f32>(f(f(saturate(vec4<f32>(v.a.x))) * -9f), vec4<f32>(), vec4<f32>(), vec4<f32>())[u_input.c.x % 4u].zzy, vec4<f32>().x);
}
```

**Buffers, as in the spec**

```
input: u_input: a = 1437411845, b = (1060639638, 1808430725, 215561672), c = (3464213656, 1746834240) (24 bytes of padding)
  bytes [5, 42, 173, 85, 165, 65, 164, 119, 166, 21, 103, 60, 20, 206, 153, 246, 150, 19, 56, 63, 133, 118, 202, 107, 200, 53, 217, 12, 72, 248, 152, 240, 152, 180, 123, 206, 64, 147, 30, 104, 108, 99, 54, 221, 241, 101, 15, 146]
expectedOutput: s_output: a = (-90, -90, -90), c = 0
  bytes [0, 0, 180, 194, 0, 0, 180, 194, 0, 0, 180, 194, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=3266576384 i32=-1028390912 f32=-90 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 4 | u32=3266576384 i32=-1028390912 f32=-90 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 8 | u32=3266576384 i32=-1028390912 f32=-90 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 13. shader_06fa4e75

Mutant 221891, `src/compiler/nir/nir_opt_loop_unroll.c`, line 1121, in `uniform_input.spec.ts`.

**Mutation**

```
Replace expression at src/compiler/nir/nir_opt_loop_unroll.c, 1121:15--1121:72

Original expression:

loop->info->limiting_terminator->exact_trip_count_unknown

Replacement expression:

false
```

**Shader**

```wgsl
struct UniformBuffer {
    a: i32,
}

struct StorageBuffer {
    a: u32,
    b: mat3x4<f32>,
}

@group(0) @binding(0) var<uniform> u_input: UniformBuffer;

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<private> v: vec2<f32>;

var<private> LOOP_COUNTERS: array<u32, 1>;

fn g(v: vec3<f32>) -> vec3<f32> {
    return select(v, vec3<f32>(10f), any((abs(v) < vec3<f32>(0.1f))) || any(abs(v) >= vec3<f32>(16777216f)));
}

fn f() -> mat2x4<f32> {
    while (8i == u_input.a) {
        if (LOOP_COUNTERS[0u] >= 1u) {
            break;
        }
        (LOOP_COUNTERS)[0u] = LOOP_COUNTERS[0u] + 1u;
        (v).x = g(min(vec4<f32>().wyx, mat3x3<f32>()[select(abs(0i) % 3i, 0i, 0i == i32(-2147483648))])).x;
    }
    return mat2x4<f32>();
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(3u, mat3x4<f32>(f()[select(abs(5i) % 2i, 0i, 5i == i32(-2147483648))], vec4<f32>(v.x), f()[select(abs(5i) % 2i, 0i, 5i == i32(-2147483648))]));
}
```

**Buffers, as in the spec**

```
input: u_input: a = -957446233
  bytes [167, 135, 238, 198]
expectedOutput: s_output: a = 3, b = ((0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)) (padding bytes are 0)
  bytes [3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 32 | u32=0 i32=0 f32=0 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 36 | u32=0 i32=0 f32=0 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 40 | u32=0 i32=0 f32=0 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 44 | u32=0 i32=0 f32=0 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 14. shader_97896134

Mutant 288084, `src/compiler/nir/nir_range_analysis.c`, line 333, in `no_input.spec.ts`.

**Mutation**

```
Replace binary operator expression at src/compiler/nir/nir_range_analysis.c, 333:10--333:88

Original binary operator expression:

result |= FP_CLASS_LT_ZERO_GT_NEG_ONE | FP_CLASS_NEG_ONE | FP_CLASS_LT_NEG_ONE

Replacement expression:

result &= (FP_CLASS_LT_ZERO_GT_NEG_ONE | FP_CLASS_NEG_ONE | FP_CLASS_LT_NEG_ONE)
```

**Shader**

```wgsl
struct S {
    a: f32,
}

struct StorageBuffer {
    a: u32,
    b: mat3x4<f32>,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

var<private> v: S;

var<private> w: vec2<f32>;

var<workgroup> wg_atomic_u32: atomic<u32>;

fn h(v: vec4<f32>) -> vec4<f32> {
    return select(v, vec4<f32>(10f), any((abs(v) < vec4<f32>(0.1f))) || any(abs(v) >= vec4<f32>(16777216f)));
}

fn g(v: vec3<f32>) -> vec3<f32> {
    return select(v, vec3<f32>(10f), any((abs(v) < vec3<f32>(0.1f))) || any(abs(v) >= vec3<f32>(16777216f)));
}

fn f1(index: i32, size: i32) -> i32 {
    return select(abs(index) % size, 0i, index == i32(-2147483648));
}

fn f() -> mat2x4<f32> {
    (w).x = g(min(vec4<f32>().wyx, mat3x3<f32>()[f1(0i, 3i)])).x;
    return mat2x4<f32>(h(h(select(vec4<f32>(v.a), vec4<f32>(), false)) * w.x), vec4<f32>());
}

@compute
@workgroup_size(1i)
fn main() {
    s_output = StorageBuffer(3u, mat3x4<f32>(f()[f1(5i, 2i)], vec4<f32>(), f()[atomicLoad(&wg_atomic_u32) % 2u]));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: a = 3, b = ((0, 0, 0, 0), (0, 0, 0, 0), (100, 100, 100, 100)) (padding bytes are 0)
  bytes [3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 200, 66, 0, 0, 200, 66, 0, 0, 200, 66, 0, 0, 200, 66]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 48 | u32=1120403456 i32=1120403456 f32=100 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 52 | u32=1120403456 i32=1120403456 f32=100 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 56 | u32=1120403456 i32=1120403456 f32=100 | u32=1092616192 i32=1092616192 f32=10 |
| 0:1 | 60 | u32=1120403456 i32=1120403456 f32=100 | u32=1092616192 i32=1092616192 f32=10 |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour


---

## 15. shader_7fd1ec1a

Mutant 326839, `src/compiler/nir/nir_split_vars.c`, line 1098, in `no_input.spec.ts`.

**Mutation**

```
Replace expression at src/compiler/nir/nir_split_vars.c, 1098:44--1098:59

Original expression:

add_usage_entry

Replacement expression:

true
```

**Shader**

```wgsl
struct StorageBuffer {
    b: f32,
}

@group(0) @binding(1) var<storage, read_write> s_output: StorageBuffer;

fn h(v: vec4<f32>) -> vec4<f32> {
    return select(v, vec4<f32>(10f), any((abs(v) < vec4<f32>(0.1f))) || any(abs(v) >= vec4<f32>(16777216f)));
}

fn g(v: vec3<f32>) -> vec3<f32> {
    return select(v, vec3<f32>(10f), any((abs(v) < vec3<f32>(0.1f))) || any(abs(v) >= vec3<f32>(16777216f)));
}

fn f(v: f32) -> f32 {
    return select(v, f32(10f), any((abs(v) < f32(0.1f))) || any(abs(v) >= f32(16777216f)));
}

fn f1(index: i32, size: i32) -> i32 {
    return select(abs(index) % size, 0i, index == i32(-2147483648));
}

@compute
@workgroup_size(1i)
fn main(@builtin(global_invocation_id) builtin_global_invocation_id: vec3<u32>) {
    let t = mat3x3<f32>();
    var r = h(step(vec4<f32>(g(ceil(t[f1(5i, 3i)])).x), vec4<f32>()));
    switch (vec3<i32>().x) {
        default: {
            var q = mat4x4<f32>();
            let r = mat4x3<f32>(vec3<f32>(), t[f1(3i, 3i)], g(trunc(vec3<f32>(q[f1(1i, 4i)].x))), t[f1(3i, 3i)]);
        }
    }
    s_output = StorageBuffer(f(dot(vec4<f32>(t[builtin_global_invocation_id.x % 3u].x).xwz, vec3<f32>(1f))));
}
```

**Buffers, as in the spec**

```
expectedOutput: s_output: b = 10
  bytes [0, 0, 32, 65]
```

**What the mutant wrote instead**

| Buffer | Byte offset | Expected | Mutant |
|---|---|---|---|
| 0:1 | 0 | u32=1092616192 i32=1092616192 f32=10 | u32=2143289344 i32=2143289344 f32=nan |

**Checked:** [ ] comments match bytes  [ ] expected output follows from the spec  [ ] no unspecified behaviour

