p = 129403459552990578380563458675806698255602319995627987262273876063027199999999

f_coeffs = [87455262955769204408909693706467098277950190590892613056321965035180446006909,
            12974562908961912291194866717212639606874236186841895510497190838007409517645,
            11783716142539985302405554361639449205645147839326353007313482278494373873961,
            55538572054380843320095276970494894739360361643073391911629387500799664701622,
            124693689608554093001160935345506274464356592648782752624438608741195842443294,
            52421364818382902628746436339763596377408277031987489475057857088827865195813,
            50724784947260982182351215897978953782056750224573008740629192419901238915128]

G_u = [95640493847532285274015733349271558012724241405617918614689663966283911276425, 1]
G_v = [23400917335266251424562394829509514520732985938931801439527671091919836508525]

Q_u = [34277069903919260496311859860543966319397387795368332332841962946806971944007,
       343503204040841221074922908076232301549085995886639625441980830955087919004, 1]
Q_v = [102912018107558878490777762211244852581725648344091143891953689351031146217393,
       65726604025436600725921245450121844689064814125373504369631968173219177046384]

enc_flag = "f9d31f988581d7f9f06239bf26513851d32e73e7ca713aae437ce2e7419a46"

F = GF(p)

R.<x> = PolynomialRing(F)
f = R(f_coeffs)
print("f =", f)
print("deg f =", f.degree())

# Check if curve is singular
# For hyperelliptic curve y^2 = f(x), discriminant of f (non-zero for smooth)
# Actually we need to check if the curve is non-singular
# A hyperelliptic curve of genus g has equation v^2 + h(u)v = f(u)
# for odd degree f

# Let's try genus 2 hyperelliptic curve: y^2 = f(x) where deg(f) = 5 or 6
# Usually we use y^2 + h(x)y = f(x) with deg(f) = 2g+1 or 2g+2

# Let's check the curve
print("\n--- Curve Analysis ---")

# Try different genus assignments
for g in [1, 2, 3]:
    if len(f_coeffs) == 2*g + 2 or len(f_coeffs) == 2*g + 1:
        print(f"Possible genus {g} (degree {len(f_coeffs)-1})")

# Check if f has repeated roots
# For y^2 = f(x), curve is nonsingular iff f has no repeated roots
disc = f.discriminant()
print("discriminant =", disc)
print("discriminant == 0?", disc == 0)

# Factor f
print("\n--- Factorization of f ---")
fac = factor(f)
print(fac)

# Check if the curve is supersingular or has special properties
# For genus 2, we want the Jacobian order
# Let's compute the cardinality of the Jacobian
# For y^2 = f(x) with deg(f) = 5 (genus 2)
# We can use the L-polynomial approach

print("\n--- Constructing the Hyperelliptic Curve ---")
# Try h(x) = 0 (characteristic not 2)
# Genus g = 2 if deg(f) = 5 or 6
if f.degree() == 5:
    g = 2
    # y^2 = f(x) is genus 2 when deg(f) = 5
elif f.degree() == 6:
    g = 2
else:
    g = f.degree() // 2  # guess

print(f"Assuming genus = {g} with deg(f) = {f.degree()}")

# For characteristic not 2, h(x) = 0
H = HyperellipticCurve(f, 0)
print("H =", H)
print("genus =", H.genus())

# Check if it's singular
try:
    J = H.jacobian()
    print("Jacobian =", J)
    # Count points on the curve
    # pts = H.count_points(n=1)
    # print("Points =", pts)
except Exception as e:
    print("Error:", e)

# Let's try to compute the order of the Jacobian
# For genus 2, we can use the zeta function
print("\n--- Jacobian Order ---")
try:
    # Count points on the curve over F_p
    N1 = H.count_points(1)
    print("#C(F_p) =", N1)
    
    # For genus 2, we need to compute the characteristic polynomial
    # of Frobenius: L(t) = t^4 + a1*t^3 + a2*t^2 + a1*p*t + p^2
    # #J(F_p) = L(1) = 1 + a1 + a2 + a1*p + p^2
    
    # Count points on curve over F_p^2
    N2 = H.count_points(2)
    print("#C(F_p^2) =", N2)
    
    # Zeta function: Z(t) = L(t) / ((1-t)(1-pt))
    # #C(F_p^k) = p^k + 1 - alpha_1^k - alpha_2^k - ... - alpha_{2g}^k
    # For genus 2: N1 = p + 1 - a1
    # N2 = p^2 + 1 - a1^2 + 2*a2
    a1 = p + 1 - N1[0]
    a2 = (N2[0] - p^2 - 1 + a1^2) // 2
    print(f"a1 = {a1}, a2 = {a2}")
    
    # Jacobian order
    jac_order = N2[0] + N1[0] + 1 - 2*p - a1 - a1*p
    # Actually: #J = 1 + a1 + a2 + a1*p + p^2
    jac_order2 = p^2 + 1 + a1 + a1*p + a2
    print(f"Jacobian order (method 1) = {jac_order}")
    print(f"Jacobian order (method 2) = {jac_order2}")
    
    # Factor the order
    print("\nFactorization of Jacobian order:")
    print(factor(jac_order2))
    
except Exception as e:
    print("Error counting points:", e)
    import traceback
    traceback.print_exc()

# Try to use the Mumford representation
print("\n--- Converting to Mumford Representation ---")
# G_u, G_v -> construct the divisor [u(x), v(x)]
# G_u = [u0, u1, ..., 1] means u(x) = x^deg + ... + u0
# G_v = [v0, v1, ...]

def poly_from_list(coeffs_list, var):
    """Convert [c0, c1, ..., 1] or [c0, c1, ...] to polynomial"""
    # If the last element is 1, it represents the monic leading coefficient
    if coeffs_list[-1] == 1:
        # Remove trailing 1 and add it as the leading coefficient
        coeffs = coeffs_list[:-1]
        # u(x) = x^deg + ... + c1*x + c0
        # So we need to reverse and prepend the leading 1
        return var**len(coeffs) + sum(c * var**i for i, c in enumerate(reversed(coeffs)))
    else:
        return sum(c * var**i for i, c in enumerate(coeffs_list))

# Wait, let me reconsider the representation
# G_u = [95640493847532285274015733349271558012724241405617918614689663966283911276425, 1]
# This could mean u(x) = x^2 + u1*x + u0, but with only 2 values (the leading 1 is already implicit)
# Actually: if u = [u0, u1, ..., u_{d-1}, 1], then u(x) = x^d + u_{d-1}*x^{d-1} + ... + u0

# Let me try a different approach:
# For G_u = [c, 1]: u(x) = x + c? Or u(x) = x^2 + c*x + 1? 
# For G_u = [c0, c1, 1]: u(x) = x^2 + c1*x + c0

# Actually wait - G_u has 2 elements, last is 1
# So: degree 1 polynomial: u(x) = x + G_u[0] (the 1 is the leading coefficient)
# So G_u = [c] where u(x) = x + c ... no wait, the 1 is included as the last element to mark monic

# Let me re-read: G_u=[95640493847532285274015733349271558012724241405617918614689663966283911276425, 1]
# This is 2 elements: [c, 1]
# The 1 marks it as monic with implicit leading coefficient
# So: u(x) = x + c (since deg=1 for single coefficient before 1)

# Actually, I think the convention is:
# [c, 1] means u(x) = x + c where the constant term is c and x coefficient is 1
# [c0, c1, 1] means u(x) = x^2 + c1*x + c0

u_G = x + G_u[0]
v_G = F(G_v[0])  # constant polynomial

u_Q = x^2 + Q_u[1]*x + Q_u[0]
v_Q = Q_v[1]*x + Q_v[0]

print("u_G =", u_G)
print("v_G =", v_G)
print("u_Q =", u_Q)
print("v_Q =", v_Q)

# Verify: v^2 + h*v ≡ f (mod u)
# With h = 0: v^2 ≡ f (mod u)
print("\n--- Verifying G is on the curve ---")
rhs_G = (v_G^2 - f) % u_G
print("(v_G^2 - f) mod u_G =", rhs_G)
print("Is zero?", rhs_G == 0)

print("\n--- Verifying Q is on the curve ---")
rhs_Q = (v_Q^2 - f) % u_Q
print("(v_Q^2 - f) mod u_Q =", rhs_Q)
print("Is zero?", rhs_Q == 0)

# Construct divisor objects
# In Sage, a divisor is represented as [u(x), v(x)]
# Using the Jacobian

try:
    J = H.jacobian()
    
    # Create divisor from Mumford representation
    # We need to use J(FF)
    D_G = J(F)([u_G, v_G])
    print("G divisor =", D_G)
    
    D_Q = J(F)([u_Q, v_Q])
    print("Q divisor =", D_Q)
    
    # Try discrete log
    print("\n--- Attempting discrete log ---")
    # This may fail if the order is too large
    try:
        d = discrete_log(D_Q, D_G, operation='+')
        print("d =", d)
    except Exception as e:
        print("Discrete log failed:", e)
        
except Exception as e:
    print("Error creating divisors:", e)
    import traceback
    traceback.print_exc()
