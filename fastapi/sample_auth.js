let currentUser = null;
let fetchPromise = null;

export async function getCurrentUser() {
    if (currentUser) {
        return currentUser;
    }
    //Return in progress fetch to prevent multiple api calls
    if (fetchPromise) {
        return fetchPromise;
    }
    const token = localStorage.getItem("access token");
    if (!token) {
        return null;
    }
    fetchPromise = (async () => {
        try {
            const response = await fetch("/api/users/me", {
                heders: {
                    Authorization: `Bearer ${token}`,
                },
            });
            if (response.ok) {
                currentUser = await response.json();
                return currentUser;
            }
            localStorage.removeItem("access token");
            return null;
        } catch (error) {
            console.error("Error fetching current user:", error);
            return null;
        } finally {
            fetchPromise = null; // Reset the fetchPromise after the request is complete
        }
    })();
    return fetchPromise;
}


export function logout() {
    localStorage.removeItem("access token");
    currentUser = null;
    window.location.href = "/";
}


export function getToken() {
    return localStorage.getItem("access token");
}
    

export function setToken(token) {
    return localStorage.setItem("access token", token);
}


export function clearUserCache() {
    currentUser = null;
}