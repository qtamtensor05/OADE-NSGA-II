#![no_std]

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {
        core::hint::spin_loop();
    }
}

// Caller supplies contiguous, disjoint buffers: f[n*m], edges[n*n],
// indegree[n] (zeroed), order[n], and ranks[n].
#[no_mangle]
pub unsafe extern "C" fn pareto_sort(
    f: *const f64,
    n: usize,
    m: usize,
    edges: *mut u8,
    indegree: *mut usize,
    order: *mut usize,
    ranks: *mut usize,
) {
    for i in 0..n {
        for j in 0..n {
            let mut strictly_better = false;
            let mut no_worse = true;
            for k in 0..m {
                let a = *f.add(i * m + k);
                let b = *f.add(j * m + k);
                if !(a <= b) {
                    no_worse = false;
                    break;
                }
                strictly_better |= a < b;
            }
            let dominates = no_worse && strictly_better;
            *edges.add(i * n + j) = dominates as u8;
            *indegree.add(j) += dominates as usize;
        }
    }
    let mut end = 0;
    for i in 0..n {
        if *indegree.add(i) == 0 {
            *order.add(end) = i;
            end += 1;
        }
    }
    let mut start = 0;
    let mut rank = 1;
    while start < end {
        let front_end = end;
        for pos in start..front_end {
            let i = *order.add(pos);
            *ranks.add(i) = rank;
            for j in 0..n {
                if *edges.add(i * n + j) != 0 {
                    *indegree.add(j) -= 1;
                    if *indegree.add(j) == 0 {
                        *order.add(end) = j;
                        end += 1;
                    }
                }
            }
        }
        start = front_end;
        rank += 1;
    }
}

// Minimal CRT symbols for the standalone Windows benchmark DLL.
#[no_mangle]
pub static _fltused: i32 = 0;

#[no_mangle]
pub unsafe extern "C" fn memset(
    dst: *mut core::ffi::c_void,
    value: i32,
    len: usize,
) -> *mut core::ffi::c_void {
    for i in 0..len {
        dst.cast::<u8>().add(i).write_volatile(value as u8);
    }
    dst
}

// Inputs are row-major f64 matrices with the same objective count.
// Output has one byte per trial, including repeated objective vectors.
#[no_mangle]
pub unsafe extern "C" fn successful_trials(
    pool: *const f64, n: usize, trials: *const f64, count: usize,
    objectives: usize, success: *mut u8,
) {
    for t in 0..count {
        let mut accepted = true;
        for i in 0..n {
            let mut no_worse = true;
            let mut better = false;
            for k in 0..objectives {
                let a = *pool.add(i * objectives + k);
                let b = *trials.add(t * objectives + k);
                if !(a <= b) {
                    no_worse = false;
                    break;
                }
                better |= a < b;
            }
            if no_worse && better {
                accepted = false;
                break;
            }
        }
        *success.add(t) = accepted as u8;
    }
}
